const csrftoken = document.getElementById("csrfToken").value;

$(document).ready(function () {
	$("#BatchTable").DataTable();
});

$(document).ready(function () {
	let batchID = "";

	$(document).on("click", "#SupplierInsp", function () {
		batchID = $(this).data("batch");
		$("#inwardBatchId").val(batchID);
		$("#supplierModal").modal("show");
	});

	$(document).on("click", "#InwardInsp", function () {
		batchID = $(this).data("batch");
		$("#inwardBatchId").val(batchID);
		$("#inwardModal").modal("show");
	});

	FilePond.registerPlugin(FilePondPluginFileValidateType);

	FilePond.create(document.querySelector("#filepondInput1"), {
		acceptedFileTypes: ["application/pdf"], // Restrict to PDF only
		maxFileSize: "3MB", // Limit to 3MB,
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "/forge_supplier/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					formData.append("batch_id", batchID);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});

	FilePond.create(document.querySelector("#filepondInput2"), {
		acceptedFileTypes: ["application/pdf"],
		maxFileSize: "3MB",
		labelFileTypeNotAllowed: "Only PDF files are allowed.",
		fileValidateTypeLabelExpectedTypes: "Expected a PDF",
		credits: false,
		server: {
			process: {
				url: "forge_inward/",
				method: "POST",
				headers: {
					"X-CSRFToken": csrftoken,
				},
				ondata: (formData) => {
					let batchId = batchID;
					formData.append("batch_id", batchId);
					return formData;
				},
				onload: (res) => {
					try {
						const jsonResponse = JSON.parse(res);

						if (jsonResponse.error) {
							Swal.fire({
								icon: "error",
								title: "Upload Failed",
								text: jsonResponse.error,
							});
						} else {
							Swal.fire({
								icon: "success",
								title: "Success",
								text: jsonResponse.message,
							}).then(() => {
								location.reload();
							});
						}
					} catch (e) {
						console.error("Invalid JSON response:", res);
						Swal.fire({
							icon: "error",
							title: "Upload Failed",
							text: "Unexpected server response.",
						});
					}
				},
				onerror: (err) => {
					console.error("Upload error", err);
					Swal.fire({
						icon: "error",
						title: "Upload Failed",
						text: "An error occurred while uploading.",
					});
				},
			},
		},
	});
});
