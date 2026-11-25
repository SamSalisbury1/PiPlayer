// Media Controls
const scanButton        = document.getElementById("scan-button");
const previousButton    = document.getElementById("previous-button");
const togglePlayButton  = document.getElementById("toggle-play-button");
const nextButton        = document.getElementById("next-button");
const stopButton        = document.getElementById("stop-button");

scanButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "scan"
        })
    });
});

previousButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "previous"
        })
    });
});

togglePlayButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "toggle play"
        })
    });
});

nextButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "next"
        })
    });
});

stopButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "stop"
        })
    });
});

// UI Animations
document.querySelectorAll(".media-control-button").forEach(mediaControlButton => {
    mediaControlButton.addEventListener("click", () => {
        const ripple = document.createElement("span");

        ripple.classList.add("ripple");
        mediaControlButton.appendChild(ripple);

        ripple.addEventListener("animationend", () => {
            ripple.remove();
        });
    });
});

// Handle UI changes set by the backend through SSE
const eventSource = new EventSource("api/events");

eventSource.onmessage = (event) => {
    console.log(event)

    const status = JSON.parse(event.data);

    updateUI(status);
}

eventSource.onerror = (error) => {
    console.error("SSE connection error:", error);
};

function updateUI(status) {
    const isScanningOrStopped = status.state === "scanning" || status.state === "stopped";

    previousButton.disabled = isScanningOrStopped;
    togglePlayButton.disabled = isScanningOrStopped;
    nextButton.disabled = isScanningOrStopped;
}

async function checkStatus() {

    try {

        const response = await fetch("/api/status");
        const data = await response.json();

        console.log("Player status:", data);

    } catch (error) {

        console.error("Could not connect to player:", error);

    }

}

checkStatus();