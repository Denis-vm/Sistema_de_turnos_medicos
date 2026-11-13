document.addEventListener("DOMContentLoaded", function () {

    const coberturaSi = document.getElementById("cobertura_si");
    const coberturaNo = document.getElementById("cobertura_no");
    const selectCobertura = document.getElementById("id_cobertura");

    // Si no estamos en el paso de datos del paciente,
    // no necesitamos ejecutar nada más.
    if (!coberturaSi || !coberturaNo || !selectCobertura) {
        return;
    }

    function actualizarCobertura() {

        if (coberturaSi.checked) {
            selectCobertura.disabled = false;
            selectCobertura.required = true;
        } else {
            selectCobertura.disabled = true;
            selectCobertura.required = false;
            selectCobertura.value = "";
        }
    }

    coberturaSi.addEventListener("change", actualizarCobertura);
    coberturaNo.addEventListener("change", actualizarCobertura);

    actualizarCobertura();

});
