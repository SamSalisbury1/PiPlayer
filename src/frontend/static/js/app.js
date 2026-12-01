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
    const status = JSON.parse(event.data);

    updateUI(status);
}

eventSource.onerror = (error) => {
    console.error("SSE connection error:", error);
};

function disablePlaybackControls(currentState) {
    const isScanningOrStopped = currentState === "scanning" || currentState === "stopped";

    previousButton.disabled = isScanningOrStopped;
    togglePlayButton.disabled = isScanningOrStopped;
    nextButton.disabled = isScanningOrStopped;
}

function toggleActivePlaybackIcon(currentState) {
    const playIcon = document.getElementById("play-icon");
    const pauseIcon = document.getElementById("pause-icon");

    if (currentState === "playing") {
        pauseIcon.classList.remove("disabled");
        playIcon.classList.add("disabled");
    } else {
        playIcon.classList.remove("disabled");
        pauseIcon.classList.add("disabled");
    }
}

function updateTitleScroll() {
    document.querySelectorAll(".scrolling-text").forEach(text => {
        const container = text.closest(".text-scroll-container");
        const overflow = text.scrollWidth - container.clientWidth;

        if (overflow > 0) {
            text.style.setProperty("--scroll-distance", `-${overflow}px`);
            text.classList.add("scrolling");
        } else {
            text.classList.remove("scrolling");
            text.style.removeProperty("--scroll-distance");
        }
    });
}

function updateUI(status) {
    // Get state data
    const currentState = status.state;
    const isNonPlaybackState = currentState === "scanning" || currentState === "stopped";

    // Get UI elements
    const title         = document.getElementById("title");
    const subtitle      = document.getElementById("subtitle");
    const timeElapsed   = document.getElementById("time-elapsed");
    const timeReamining = document.getElementById("time-remaining");

    // Disable media controls given we are in a state with limited interactivity
    disablePlaybackControls(currentState)

    // Use pause icon when we are in playing state - otherwise use play icon
    toggleActivePlaybackIcon(currentState);

    // Update playback menu
    if (isNonPlaybackState) {
        title.innerText = String(currentState).charAt(0).toUpperCase() + String(currentState).slice(1);     // Set first character to uppercase
        subtitle.innerText = currentState === "stopped" ? 
            "Please select scan and present a card" : 
            "Waiting for NFC card...";
        timeElapsed.innerText = "0:00";
        timeReamining.innerText = "-0:00";
    } else {
        title.innerText = status.song_title;
        subtitle.innerText = status.album_name;
        timeElapsed.innerText = status.time_elapsed;
        timeReamining.innerText = "-" + status.time_remaining;
    }

    // We want to add a scrolling marquee for long track title / album names
    updateTitleScroll();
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