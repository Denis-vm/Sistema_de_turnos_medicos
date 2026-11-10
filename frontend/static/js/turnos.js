document.addEventListener("DOMContentLoaded", function () {
    /* console.log("JavaScript de turnos cargado correctamente"); */
    // Elementos del formulario
    const botonesAgendar = document.querySelectorAll(".btn-agendar");

    const camposPaciente = [
        "dni",
        "nombre",
        "apellido",
        "fecha_nacimiento",
        "email",
        "telefono"
    ];

    const especialidadSeleccionada = document.getElementById("especialidad-seleccionada");
    const idEspecialidad = document.getElementById("id_especialidad");
    const mensajeEspecialidad = document.getElementById("mensaje-especialidad");

    const coberturaSi = document.getElementById("cobertura_si");
    const coberturaNo = document.getElementById("cobertura_no");
    const selectCobertura = document.getElementById("id_cobertura");

    const botonContinuar = document.getElementById("btn-continuar");

    // Al principio, el desplegable de cobertura está deshabilitado
    selectCobertura.disabled = true;

    // Seleccionar una especialidad
    botonesAgendar.forEach(function (boton) {

        boton.addEventListener("click", function () {

            const id = this.dataset.id;
            const nombre = this.dataset.nombre;

            // Guardamos la especialidad seleccionada
            idEspecialidad.value = id;
            especialidadSeleccionada.textContent = nombre;

            // Habilitamos los datos del paciente
            camposPaciente.forEach(function (campo) {
                document.getElementById(campo).disabled = false;
            });

            // Habilitamos las opciones de cobertura
            coberturaSi.disabled = false;
            coberturaNo.disabled = false;

            // Ocultamos el mensaje inicial
            mensajeEspecialidad.classList.add("d-none");

            // Habilitamos el botón Continuar
            botonContinuar.disabled = false;

        });

    });

    // Controlar la selección de cobertura médica
    coberturaSi.addEventListener("change", function () {

        if (this.checked) {
            selectCobertura.disabled = false;
            selectCobertura.required = true;
        }

    });

    coberturaNo.addEventListener("change", function () {

        if (this.checked) {
            selectCobertura.disabled = true;
            selectCobertura.required = false;
            selectCobertura.value = "";
        }

    });

});
