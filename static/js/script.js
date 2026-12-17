
const imageInput = document.getElementById("imageInput");
const imagePreview = document.getElementById("imagePreview");
const predictButton = document.getElementById("predictButton");
const resultDiv = document.getElementById("result");

// Display selected image
imageInput.addEventListener("change", function () {
    const file = this.files[0];

    if (file) {
        imagePreview.src = URL.createObjectURL(file);
        imagePreview.classList.remove("d-none");
        resultDiv.innerHTML = "";
    }
});

// Send image to Flask backend
predictButton.addEventListener("click", async function () {

    const file = imageInput.files[0];

    if (!file) {
        resultDiv.innerHTML =
            '<p class="text-danger">Please select an image first.</p>';
        return;
    }

    const formData = new FormData();
    formData.append("image", file);

    predictButton.disabled = true;
    predictButton.textContent = "Analyzing...";

    resultDiv.innerHTML =
        '<p class="text-primary">Please wait while AI analyzes your image...</p>';

    try {
        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Prediction failed.");
        }

        resultDiv.innerHTML = `
            <div class="alert alert-success">
                <h5>Prediction Result</h5>
                <p><strong>Disease:</strong> ${data.predicted_disease}</p>
                <p><strong>Confidence:</strong> ${data.confidence}%</p>
            </div>
        `;

    } catch (error) {
        resultDiv.innerHTML =
            `<p class="text-danger">${error.message}</p>`;
    } finally {
        predictButton.disabled = false;
        predictButton.textContent = "Analyze Image";
    }
});
