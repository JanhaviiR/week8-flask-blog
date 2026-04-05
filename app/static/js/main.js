document.querySelectorAll(".alert").forEach((element) => {
    setTimeout(() => {
        const alert = bootstrap.Alert.getOrCreateInstance(element);
        alert.close();
    }, 5000);
});
