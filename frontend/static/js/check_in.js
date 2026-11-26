document.addEventListener("DOMContentLoaded", function () {

    const botonQR = document.getElementById("btnEscanearQR");
    const lectorQR = document.getElementById("lectorQR");
    const resultadoQR = document.getElementById("resultadoQR");
    const campoCodigo = document.getElementById("codigo");

    if (!botonQR || !lectorQR || !resultadoQR || !campoCodigo) {
        return;
    }

    let escaner = null;
    let escaneando = false;

    botonQR.addEventListener("click", async function () {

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

            await escaner.start(
                { facingMode: "environment" },
                {
                    fps: 10,
                    qrbox: { width: 250, height: 250 }
                },
                async function (codigoLeido) {

                    campoCodigo.value = codigoLeido;

                    resultadoQR.textContent =
                        "QR leído correctamente. Ya podés registrar la llegada.";

                    await escaner.stop();
                    await escaner.clear();

                    escaneando = false;
                    botonQR.textContent = "Escanear código QR";
                }
            );

            escaneando = true;
            botonQR.textContent = "Detener escáner";
            resultadoQR.textContent = "Apuntá la cámara al código QR.";

        } catch (error) {
            resultadoQR.textContent =
                "No se pudo acceder a la cámara. Verificá los permisos del navegador.";

            console.error(error);
        }
    });
});
