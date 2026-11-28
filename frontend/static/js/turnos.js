
document.addEventListener("DOMContentLoaded", function () {

    // CAMPOS DEL FORMULARIO
    const dni = document.getElementById("dni");
    const nombre = document.getElementById("nombre");
    const apellido = document.getElementById("apellido");
    const telefono = document.getElementById("telefono");

    // VALIDAR DNI: solamente números, máximo 8.
    if (dni) {
        dni.addEventListener("input", function () {
            dni.value = dni.value.replace(/[^0-9]/g, "").slice(0, 8);
        });
    }

    // VALIDAR TELÉFONO: solamente números, máximo 10.
    if (telefono) {
        telefono.addEventListener("input", function () {
            telefono.value = telefono.value.replace(/[^0-9]/g, "").slice(0, 10);
        });
    }

    // VALIDAR NOMBRE Y APELLIDO.
    // Permite letras, tildes, espacios, apóstrofes y guiones.
    const camposNombre = [nombre, apellido];

    camposNombre.forEach(function (campo) {
        if (campo) {
            campo.addEventListener("input", function () {
                campo.value = campo.value.replace(
                    /[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ '\-]/g,
                    ""
                );
            });
        }
    });

    // CONTROL DE COBERTURA
    const coberturaSi = document.getElementById("cobertura_si");
    const coberturaNo = document.getElementById("cobertura_no");
    const selectCobertura = document.getElementById("id_cobertura");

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
