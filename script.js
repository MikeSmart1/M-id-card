const form = document.getElementById("studentForm");
const photoInput = document.getElementById("photo");
const result = document.getElementById("result");
const downloadLink = document.getElementById("downloadLink");

const fields = {
    name: document.getElementById("name"),
    admission: document.getElementById("admission"),
    student_class: document.getElementById("student_class"),
    academic_year: document.getElementById("academic_year")
};

function updatePreview() {
    document.getElementById("previewName").textContent = fields.name.value || "Student Name";
    document.getElementById("previewAdmission").textContent = fields.admission.value || "ADMISSION NUMBER";
    document.getElementById("previewClass").textContent = fields.student_class.value || "Class";
    document.getElementById("previewYear").textContent = fields.academic_year.value || "Academic Year";
}
Object.values(fields).forEach(field => field.addEventListener("input", updatePreview));

photoInput.addEventListener("change", () => {
    const file = photoInput.files[0];
    if (!file) return;
    const imageUrl = URL.createObjectURL(file);
    document.getElementById("photoPreview").innerHTML = `<img src="${imageUrl}" alt="Selected student photo">`;
    document.getElementById("cardPhoto").innerHTML = `<img src="${imageUrl}" alt="Student photo preview">`;
});

form.addEventListener("submit", async event => {
    event.preventDefault();
    result.className = "result";
    result.textContent = "Generating student ID card...";
    downloadLink.hidden = true;
    const button = form.querySelector("button[type=submit]");
    button.disabled = true;

    try {
        const response = await fetch("/generate", { method: "POST", body: new FormData(form) });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || "Generation failed.");
        result.className = "result success";
        result.textContent = "✓ " + data.message;
        downloadLink.href = data.image;
        downloadLink.hidden = false;
    } catch (error) {
        result.className = "result error";
        result.textContent = error.message;
    } finally {
        button.disabled = false;
    }
});
updatePreview();