const form = document.getElementById("student-form");
const summary = document.getElementById("form-errors");
const summaryList = summary.querySelector("ul");
const feedback = document.getElementById("field-feedback");
const controls = form.querySelectorAll("input, select");

function validationMessage(field) {
    const validity = field.validity;
    if (validity.badInput) {
        return field.type === "date" ? "введите полную дату рождения." : "введите число.";
    }
    if (!field.value.trim()) {
        if (!field.required) return "";
        return field.tagName === "SELECT" ? "выберите значение." : "заполните поле.";
    }
    if (validity.patternMismatch) {
        return field.dataset.formatError + ".";
    }
    if (field.type === "date" && validity.rangeOverflow) {
        return `студенту должно быть не менее ${field.dataset.minAge} лет.`;
    }
    if (field.id === "course") {
        if (!/^[0-9]+$/.test(field.value)) return "введите целое число.";
        if (validity.rangeUnderflow) return "укажите курс от 1.";
        // BigInt сравнивает целые числа без округления.
        if (BigInt(field.value) > BigInt(field.max)) return "номер курса слишком велик.";
    }
    if (field.id === "height" || field.id === "weight") {
        if (field.valueAsNumber <= 0) return "введите число больше нуля.";
    }
    if (field.id === "average_grade" && validity.rangeUnderflow) {
        return "средний балл должен быть не меньше нуля.";
    }
    return validity.valid ? "" : "проверьте значение.";
}

function showFieldError(field) {
    const message = validationMessage(field);
    const error = document.getElementById(field.id + "_error");
    const changed = error.textContent !== message;
    error.textContent = message;

    if (message) {
        field.setAttribute("aria-invalid", "true");
    } else {
        field.setAttribute("aria-invalid", "false");
    }
    return changed;
}

function updateSummary() {
    summaryList.textContent = "";
    for (const field of controls) {
        if (field.getAttribute("aria-invalid") !== "true") continue;
        const error = document.getElementById(field.id + "_error");
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = "#" + field.id;
        link.textContent = field.labels[0].textContent.trim() + ": " + error.textContent;
        item.append(link);
        summaryList.append(item);
    }
    summary.hidden = summaryList.children.length === 0;
}

for (const field of controls) {
    field.addEventListener("blur", () => {
        const alreadyInvalid = field.getAttribute("aria-invalid") === "true";
        if (!field.value && !field.validity.badInput && !alreadyInvalid) return;
        if (!showFieldError(field)) return;

        const message = document.getElementById(field.id + "_error").textContent;
        feedback.textContent = message ? field.labels[0].textContent.trim() + ": " + message : "";
        if (!summary.hidden) updateSummary();
    });
    field.addEventListener("input", () => {
        if (field.getAttribute("aria-invalid") !== "true") return;
        const changed = showFieldError(field);
        if (changed && !summary.hidden) updateSummary();
    });
}

summary.addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (!link) return;
    event.preventDefault();
    document.getElementById(link.hash.slice(1)).focus();
});

form.addEventListener("submit", (event) => {
    for (const field of controls) {
        showFieldError(field);
    }
    updateSummary();
    if (!summary.hidden) {
        event.preventDefault();
        feedback.textContent = "";
        summary.focus();
    }
});

// С JavaScript показываем свой список ошибок вместо всплывающей подсказки браузера.
form.noValidate = true;
if (!summary.hidden) summary.focus();
