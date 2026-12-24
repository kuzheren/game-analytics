for (const form of document.querySelectorAll('form[action^="/import/"]')) {
    form.addEventListener("submit", function () {
        const button = form.querySelector("button")
        button.disabled = true
        button.textContent = "Processing…"
    })
}
