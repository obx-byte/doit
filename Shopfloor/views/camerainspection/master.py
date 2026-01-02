from django.http import JsonResponse, StreamingHttpResponse
import cv2,json
from django.shortcuts import render
from ...models.FiModels import InspectionReport
from django.http import StreamingHttpResponse
from .camera import get_frame,cap
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from datetime import datetime
from .tcp_socket import LAST_SOCKET_DATA

""" Live Camera Feed View """
def mjpeg_generator():
    while True:
        frame = get_frame()
        if frame is None:
            continue

        ret, jpeg = cv2.imencode('.jpg', frame)
        if not ret:
             cap.set(cv2.CAP_PROP_POS_FRAMES, 0)  
             continue
        _, jpeg = cv2.imencode(".jpg", frame)
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            jpeg.tobytes() + b"\r\n"
        )


"""  Live Camera Stream View """
def camera_live(request):
    return StreamingHttpResponse(
        mjpeg_generator(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )



""" Report View """
def camera_report_view(request):
    report=InspectionReport.objects.all()
    return render(request, "Report/FI/cam-report.html",{"reports":report})




""" Capture Image View """

@csrf_exempt
def capture_image(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    try:
        data = json.loads(request.body.decode("utf-8"))
        b_code=data.get('batch')
        v_code=data.get('vendor')
        c_code=data.get('charge')
        p_code=data.get('part')
        frame = get_frame()
     

        if frame is None:
            return JsonResponse({"error": "Camera not ready"}, status=500)

        ok, buf = cv2.imencode(".jpg", frame)
        print("BufferImage",buf)
        if not ok:
            return JsonResponse({"error": "Image encode failed"}, status=500)

        img_bytes = buf.tobytes()

        InspectionReport.objects.create(
            batch_code=b_code,
            charge_code=c_code,
            part_code=p_code,
            vendor_code=v_code,
            image=img_bytes,         
            status="OK",
            time=datetime.now().strftime("%H:%M:%S"),
            date_created=datetime.now().date()
        )

        return JsonResponse({"status": "saved_and_socket_resumed"})

    except Exception as e:
        print("Capture error:", e)
        return JsonResponse({"error": str(e)}, status=500)



@csrf_exempt
def camera_data(request):
    global LAST_SOCKET_DATA

    if request.method == "POST":
        if request.body:
            try:
                data = json.loads(request.body.decode("utf-8"))
                LAST_SOCKET_DATA = data.get("data", LAST_SOCKET_DATA)
            except json.JSONDecodeError:
                pass 

    if not LAST_SOCKET_DATA:
        return JsonResponse({"status": "waiting"})
    
    is_duplicate=InspectionReport.objects.filter(part_code=LAST_SOCKET_DATA[:4],batch_code=LAST_SOCKET_DATA[4:]).exists()
    return JsonResponse({
        "status": "duplicate" if is_duplicate else "ok",
        "charge_code": "A7152693506",
        "batch_code": LAST_SOCKET_DATA[:4],
        "part_code": LAST_SOCKET_DATA[4:],
        "vendor_code": "1609980"
    })


"""Camera Inspection Page View"""
@csrf_exempt
def camera(request):
    return render(request, "camera_inspection/camera.html")



@csrf_exempt
def camera_decision(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=405)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    result = data.get("result")      
    batch  = data.get("batch")
    part   = data.get("part")

    print("DECISION RECEIVED:", result, batch, part)
    return JsonResponse({"status": "saved"})