from django.urls import path
from ..views.camerainspection.master import (
    camera_report_view,
    camera_live,
    camera,
    capture_image,
    camera_data,
    camera_decision

                                         
)





_camera = [
    path("camera/report", camera_report_view), 
    path("camera/",camera),
    path("camera/data",camera_data,name="camera_data"),
    path("camera/live/", camera_live, name="camera_live"),  
    path("camera/capture/",capture_image, name="camera_capture"),
    path("camera/decision/", camera_decision, name="camera_decision"),

]



urlspattern = [
        *_camera
    ]