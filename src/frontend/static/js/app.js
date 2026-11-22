const playButton = document.getElementById("play-button");
const scanButton = document.getElementById("scan-button");

playButton.addEventListener("click", async () => {
    await fetch("/api/action", {
        method: "POST", 
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            action: "play"
        })
    });
});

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