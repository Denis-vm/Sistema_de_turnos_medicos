
document.addEventListener("DOMContentLoaded", function () {

    const botonQR = document.getElementById("btnEscanearQR");
    const lectorQR = document.getElementById("lectorQR");
    const resultadoQR = document.getElementById("resultadoQR");
    const campoCodigo = document.getElementById("codigo");
    const campoIdTurno = document.getElementById("id_turno");
    const formulario = document.getElementById("formCheckin");

    if (!botonQR || !lectorQR || !resultadoQR ||
        !campoCodigo || !campoIdTurno || !formulario) {
        return;
    }

    let escaner = null;
    let escaneando = false;
    let procesando = false;

    botonQR.addEventListener("click", async function () {

        // Si la cámara está activa, detenerla.
        if (escaneando) {
            await escaner.stop();
            await escaner.clear();

            escaneando = false;
            botonQR.textContent = "Escanear código QR";
            resultadoQR.textContent = "Escaneo detenido.";
            return;
        }

        try {
            escaner = new Html5Qrcode("lectorQR");

            resultadoQR.textContent = "Solicitando acceso a la cámara...";

            await escaner.start(
                { facingMode: "environment" },
                {
                    fps: 10,
                    qrbox: { width: 250, height: 250 }
                },

                // Esta función se ejecuta cuando se detecta un QR.
                async function (codigoLeido) {

                    if (procesando) {
                        return;
                    }

                    procesando = true;

                    campoCodigo.value = codigoLeido.trim();
                    campoIdTurno.value = "";

                    resultadoQR.textContent =
                        "Código detectado. Registrando llegada...";

                    botonQR.disabled = true;

                    try {
                        await escaner.stop();
                        await escaner.clear();
                    } catch (error) {
                        console.error(error);
                    }

                    escaneando = false;

                    // Enviar el formulario solamente después de leer el QR.
                    formulario.submit();
                }
            );

            // La cámara ya está abierta.
            escaneando = true;
            botonQR.textContent = "Detener cámara";
            resultadoQR.textContent =
                "Cámara activa. Apuntá al código QR del paciente.";

        } catch (error) {

            resultadoQR.textContent =
                "No se pudo abrir la cámara. Verificá los permisos del navegador.";

            console.error("Error al iniciar cámara:", error);
        }
    });

});
