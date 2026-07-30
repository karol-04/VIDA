const notificacao = document.getElementById("notificacao");
const statusEsp32 = document.getElementById("statusEsp32");

let alertaAtivo = false;
let contadorEmergencia = null;

async function obterStatus() {
    try {
        const resposta = await fetch("http://localhost:5000/status");
        const dados = await resposta.json();

        statusEsp32.innerText = dados.estado;

    } catch {
        statusEsp32.innerText = "Offline";
    }
}

async function verificarAlerta() {
    try {
        const resposta = await fetch("http://localhost:5000/alerta");
        const dados = await resposta.json();

        if (dados.alerta && !alertaAtivo) {
            alertaAtivo = true;
            exibirAlertaQueda();
        }

        if (!dados.alerta) {
            alertaAtivo = false;

            if (contadorEmergencia) {
                clearInterval(contadorEmergencia);
                contadorEmergencia = null;
            }

            notificacao.innerHTML = "";
        }

    } catch (e) {
        console.log(e);
    }
}

function exibirAlertaQueda() {
    notificacao.innerHTML = "⚠️ POSSÍVEL QUEDA DETECTADA";
    alert("ATENÇÃO! Possível queda detectada.");

    iniciarContagemEmergencia();
}

function iniciarContagemEmergencia() {

    if (contadorEmergencia !== null)
        return;

    let tempo = 30;

    contadorEmergencia = setInterval(() => {

        notificacao.innerHTML =
            `⚠️ Possível queda detectada<br>${tempo}s`;

        tempo--;

        if (tempo < 0) {
            clearInterval(contadorEmergencia);
            contadorEmergencia = null;

            enviarEmergencia();
        }

    }, 1000);
}

async function enviarEmergencia() {

    try {

        await fetch("http://localhost:5000/emergencia", {
            method: "POST"
        });

        notificacao.innerHTML = "🚨 Emergência enviada";

    } catch {

        notificacao.innerHTML = "❌ Falha ao enviar emergência";

    }
}

setInterval(obterStatus, 2000);
setInterval(verificarAlerta, 1000);

obterStatus();
verificarAlerta();