"""MainViews for admin part, production, work order, and QR code listing."""

from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.db.models import (
    BooleanField,
    Case,
    DateTimeField,
    F,
    Max,
    OuterRef,
    Subquery,
    Value,
    When,
)
from django.shortcuts import get_object_or_404, redirect, render

from Accounts.models import Employee

from ...models.OperationModels import Parameters, ProcessFlow
from ...models.ProjectModels import PartNo, QmsProject
from ...models.WoModels import WorkOrderNumber
from ...utils.createLog import CreateLog


# pylint: disable=R0801
def PartnoList(request):
    """List all part numbers for the selected project."""
    slug = request.session.get("selected_project_id")
    if not slug:
        return redirect("ProjectList")

    proj_list = get_object_or_404(QmsProject, slug=slug)

    # Base queryset (only for this project)
    base_qs = PartNo.objects.filter(qmsproject=proj_list)

    # Subquery: for a given partname, return the latest created_at (within the same project)
    latest_created_sq = (
        PartNo.objects.filter(qmsproject=proj_list, part_desc=OuterRef("part_desc"))
        .values("part_desc")
        .annotate(latest_created=Max("created_at"))
        .values("latest_created")
    )

    # Annotate each PartNo with latest_created and boolean is_latest
    partnos = (
        base_qs.annotate(
            latest_created=Subquery(latest_created_sq, output_field=DateTimeField())
        )
        .annotate(
            is_latest=Case(
                When(created_at=F("latest_created"), then=Value(True)),
                default=Value(False),
                output_field=BooleanField(),
            )
        )
        .order_by("-created_at")
    )

    return render(
        request,
        "Hub/partnoList.html",
        {
            "partnos": partnos,
            "slug": slug,
            "name": "partnoList",
            "csp_nonce": request.csp_nonce,
        },
    )


@login_required(login_url="signin")
def WorkOrderBasedOnPart(request, part_id):
    """List all work orders for a given part number."""

    part_instance = get_object_or_404(PartNo, id=part_id)
    work_order_number = WorkOrderNumber.objects.only(
        "workOrderNumber", "part", "perWorkOrderQuantity", "qr_code"
    ).filter(part=part_instance)[:10]
    processflows = ProcessFlow.objects.filter(part=part_instance)
    parameters = Parameters.objects.filter(processflow__in=processflows)
    return render(
        request,
        "Hub/workorderList.html",
        {
            "workOrders": work_order_number,
            "name": "workOrderListQr",
            "part": part_instance,
            "processflows": processflows,
            "parameters": parameters,
        },
    )


@login_required(login_url="signin")
def print_qr_codes(request, part_id):
    """Render the QR code printing page for a part number."""

    part_instance = get_object_or_404(PartNo, id=part_id)

    work_orders = WorkOrderNumber.objects.filter(part=part_instance)
    processflows = ProcessFlow.objects.filter(part=part_instance)

    return render(
        request,
        "Hub/qrPrint.html",
        {
            # "part": part_instance,
            "work_orders": work_orders,
            "processflows": processflows,
            "name": "PrintQr",
            "csp_nonce": request.csp_nonce,
        },
    )
