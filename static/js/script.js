
document.addEventListener("DOMContentLoaded", function () {

    // COLOR DETECTION

    const colorButtons = document.querySelectorAll(".color-btn");

    colorButtons.forEach(button => {

        button.addEventListener("click", async function () {

            const color = this.dataset.color;

            try {
                const response = await fetch("/set_color", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ color: color })
                });

                if (!response.ok) {
                    throw new Error("Unable to change color");
                }

                colorButtons.forEach(btn =>
                    btn.classList.remove("selected")
                );

                this.classList.add("selected");

                const currentColor = document.getElementById("currentColor");

                if (currentColor) {
                    currentColor.textContent = color.toUpperCase();
                }

            } catch (error) {
                console.error(error);
            }

        });

    });


    // TRACKING COLOR

    const trackingColor = document.getElementById("trackingColor");

    if (trackingColor) {

        trackingColor.addEventListener("change", async function () {

            await fetch("/set_color", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    color: this.value
                })
            });

        });

    }


    // TRACKING ON/OFF

    const toggleButton = document.getElementById("toggleTracking");

    let trackingActive = true;

    if (toggleButton) {

        toggleButton.addEventListener("click", async function () {

            trackingActive = !trackingActive;

            try {
                const response = await fetch("/toggle_tracking", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        enabled: trackingActive
                    })
                });

                if (!response.ok) {
                    throw new Error("Unable to update tracking");
                }

                this.textContent = trackingActive
                    ? "Pause Tracking"
                    : "Resume Tracking";

                const status = document.getElementById("trackingStatus");

                if (status) {
                    status.textContent = trackingActive
                        ? "Active"
                        : "Paused";
                }

            } catch (error) {
                console.error(error);
            }

        });

    }


    // LIVE STATISTICS

    async function updateStats() {

        try {

            const response = await fetch("/stats");

            if (!response.ok) {
                return;
            }

            const data = await response.json();

            const totalFrames = document.getElementById("totalFrames");
            const totalDetections = document.getElementById("totalDetections");
            const analyticsObjects = document.getElementById("analyticsObjects");
            const analyticsColor = document.getElementById("analyticsColor");
            const objectCount = document.getElementById("objectCount");
            const trackingCount = document.getElementById("trackingCount");

            if (totalFrames) {
                totalFrames.textContent = data.total_frames;
            }

            if (totalDetections) {
                totalDetections.textContent = data.total_detections;
            }

            if (analyticsObjects) {
                analyticsObjects.textContent = data.current_objects;
            }

            if (analyticsColor) {
                analyticsColor.textContent = data.color.toUpperCase();
            }

            if (objectCount) {
                objectCount.textContent = data.current_objects;
            }

            if (trackingCount) {
                trackingCount.textContent = data.current_objects;
            }

            // COORDINATE TABLE

            const coordinateTable = document.getElementById("coordinateTable");

            if (coordinateTable) {

                if (data.history.length === 0) {
                    coordinateTable.innerHTML =
                        '<tr><td colspan="4">Waiting for objects...</td></tr>';
                } else {

                    const latest = data.history.slice(-10).reverse();

                    coordinateTable.innerHTML = latest.map(obj => `
                        <tr>
                            <td>${obj.id}</td>
                            <td>${obj.color.toUpperCase()}</td>
                            <td>${obj.x}</td>
                            <td>${obj.y}</td>
                        </tr>
                    `).join("");

                }

            }

            // ANALYTICS HISTORY TABLE

            const historyTable = document.getElementById("historyTable");

            if (historyTable) {

                if (data.history.length === 0) {
                    historyTable.innerHTML =
                        '<tr><td colspan="5">No detection history available.</td></tr>';
                } else {

                    const latest = data.history.slice(-20).reverse();

                    historyTable.innerHTML = latest.map(obj => `
                        <tr>
                            <td>${obj.id}</td>
                            <td>${obj.color.toUpperCase()}</td>
                            <td>${obj.x}</td>
                            <td>${obj.y}</td>
                            <td>${obj.time}</td>
                        </tr>
                    `).join("");

                }

            }

        } catch (error) {
            console.error("Statistics error:", error);
        }

    }


    // RESET HISTORY

    const resetButton = document.getElementById("resetHistory");

    if (resetButton) {

        resetButton.addEventListener("click", async function () {

            if (!confirm("Are you sure you want to reset detection history?")) {
                return;
            }

            const response = await fetch("/reset", {
                method: "POST"
            });

            if (response.ok) {
                updateStats();
            }

        });

    }


    // UPDATE EVERY SECOND

    updateStats();
    setInterval(updateStats, 1000);

});
