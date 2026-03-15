const API_BASE = "http://localhost:8000/api";

// Initialize UI
document.addEventListener("DOMContentLoaded", () => {
    initJointUI();
    fetchStats();
});

function initJointUI() {
    const container = document.getElementById("joints-container");
    container.innerHTML = "";
    const labels = ["Base (q1)", "Shoulder (q2)", "Elbow (q3)", "Wrist 1 (q4)", "Wrist 2 (q5)", "Wrist 3 (q6)"];
    
    for (let i = 0; i < 6; i++) {
        container.innerHTML += `
            <div class="mb-3">
                <div class="flex justify-between text-xs font-mono text-slate-400 mb-1">
                    <span>${labels[i]}</span>
                    <span id="joint-val-${i}" class="text-blue-400">0.0°</span>
                </div>
                <div class="h-2 w-full bg-slate-800 rounded-full overflow-hidden border border-slate-700">
                    <div id="joint-bar-${i}" class="h-full bg-blue-500 rounded-full joint-gauge" style="width: 50%; margin-left: 0;"></div>
                </div>
            </div>
        `;
    }
}

function updateJointsUI(ikResult) {
    if (!ikResult || !ikResult.reachable) {
        document.getElementById("ik-xyz").textContent = "UNREACHABLE";
        document.getElementById("ik-xyz").className = "text-red-500";
        document.getElementById("ik-reach").textContent = "FALSE";
        document.getElementById("ik-reach").className = "text-red-500 font-bold";
        resetJointsUI();
        return;
    }

    document.getElementById("ik-xyz").textContent = `[${ikResult.xyz_scaled.join(', ')}] cm`;
    document.getElementById("ik-xyz").className = "text-green-400";
    document.getElementById("ik-reach").textContent = "TRUE";
    document.getElementById("ik-reach").className = "text-green-400 font-bold";

    const angles = ikResult.angles;
    for (let i = 0; i < 6; i++) {
        document.getElementById(`joint-val-${i}`).textContent = `${angles[i]}°`;
        
        // Map -180...180 to 0...100%
        let percent = ((angles[i] + 180) / 360) * 100;
        document.getElementById(`joint-bar-${i}`).style.width = `${percent}%`;
        
        // Color coding based on extremeties
        if(percent < 10 || percent > 90) {
            document.getElementById(`joint-bar-${i}`).classList.replace("bg-blue-500", "bg-yellow-500");
        } else {
            document.getElementById(`joint-bar-${i}`).classList.replace("bg-yellow-500", "bg-blue-500");
        }
    }
}

function resetJointsUI() {
    for (let i = 0; i < 6; i++) {
        document.getElementById(`joint-val-${i}`).textContent = `0.0°`;
        document.getElementById(`joint-bar-${i}`).style.width = `50%`;
    }
}

async function triggerInspection() {
    const btn = document.getElementById("inspect-btn");
    btn.disabled = true;
    btn.innerHTML = `<i class="ph ph-spinner animate-spin text-xl"></i> Simulating Conveyor...`;
    
    // UI Feedback for scanning
    document.getElementById("scan-status").textContent = "SCANNING";
    document.getElementById("scan-status").className = "text-xs font-mono px-2 py-1 bg-blue-900 text-blue-300 rounded animate-pulse";
    document.getElementById("raw-feed-container").classList.add("scanning");
    document.getElementById("ai-indicator").classList.replace("bg-slate-600", "bg-blue-500");
    document.getElementById("ai-indicator").classList.add("animate-ping");

    try {
        const response = await fetch(`${API_BASE}/inspect`, { method: "POST" });
        const data = await response.json();
        
        setTimeout(() => processInspectionResult(data), 800); // Artificial delay for effect
        
    } catch (err) {
        console.error(err);
        alert("Failed to connect to simulation backend.");
    } finally {
        setTimeout(() => {
            btn.disabled = false;
            btn.innerHTML = `<i class="ph ph-scan text-xl"></i> Simulate Inspection Cycle`;
            document.getElementById("scan-status").textContent = "READY";
            document.getElementById("scan-status").className = "text-xs font-mono px-2 py-1 bg-green-900 text-green-300 rounded";
            document.getElementById("raw-feed-container").classList.remove("scanning");
            document.getElementById("ai-indicator").classList.replace("bg-blue-500", "bg-slate-600");
            document.getElementById("ai-indicator").classList.remove("animate-ping");
        }, 800);
    }
}

function processInspectionResult(data) {
    // 1. Update Images
    const aiImg = document.getElementById("ai-image");
    aiImg.src = `data:image/jpeg;base64,${data.image_b64}`;
    aiImg.classList.remove("hidden");
    document.getElementById("analysis-placeholder").classList.add("hidden");
    
    // We don't have a separate raw image right now, so we just show a slight opacity or grayscale version to pretend it's raw
    const rawImg = document.getElementById("raw-image");
    rawImg.src = `data:image/jpeg;base64,${data.image_b64}`; // Need actual raw in production
    rawImg.style.filter = "saturate(0.5)"; // Fake "raw" look
    rawImg.classList.remove("hidden");
    document.getElementById("feed-placeholder").classList.add("hidden");

    // 2. Update Status Banner
    const statusAlert = document.getElementById("status-alert");
    if(data.status === "PASS") {
        statusAlert.className = "flex flex-col justify-center transition-all duration-300 rounded-xl p-6 text-center border-2 border-green-500 bg-green-900/20";
        statusAlert.innerHTML = `
            <h3 class="text-green-400 font-medium font-mono text-sm mb-2"><i class="ph ph-check-circle"></i> QUALITY PASSED</h3>
            <div class="text-2xl font-bold tracking-wider text-green-300">ITEM ACCEPTED</div>
        `;
        resetJointsUI();
        document.getElementById("ik-xyz").textContent = "N/A (PASS)";
        document.getElementById("ik-xyz").className = "text-slate-500";
    } else {
        statusAlert.className = "flex flex-col justify-center transition-all duration-300 rounded-xl p-6 text-center border-2 border-red-500 bg-red-900/20 shadow-[0_0_30px_rgba(239,68,68,0.2)]";
        statusAlert.innerHTML = `
            <h3 class="text-red-400 font-medium font-mono text-sm mb-2"><i class="ph ph-warning"></i> DEFECT DETECTED</h3>
            <div class="text-2xl font-bold tracking-wider text-red-300 animate-pulse">${data.defect_reason.toUpperCase()}</div>
        `;
        // Trigger IK update
        updateJointsUI(data.ik_result);
    }

    // 3. Update Logs
    addLogEntry(data);

    // 4. Update Stats
    fetchStats();
}

function addLogEntry(data) {
    const tbody = document.getElementById("log-table-body");
    
    // Remove "No inspections" row if present
    if(tbody.querySelector("td[colspan='4']")) {
        tbody.innerHTML = "";
    }

    const tr = document.createElement("tr");
    tr.className = "hover:bg-slate-800/50 transition-colors";
    
    const statusBadge = data.status === "PASS" 
        ? `<span class="px-2 py-0.5 rounded text-[10px] uppercase font-bold bg-green-500/20 text-green-400 border border-green-500/30">PASS</span>`
        : `<span class="px-2 py-0.5 rounded text-[10px] uppercase font-bold bg-red-500/20 text-red-400 border border-red-500/30">REJECT</span>`;

    let coordText = data.target_coord ? `${data.target_coord.x}, ${data.target_coord.y}` : "N/A";

    tr.innerHTML = `
        <td class="px-4 py-3 border-r border-slate-700/50">
            <div class="flex items-center gap-2">
                <span class="text-slate-300">#${data.id}</span>
                <span class="text-slate-500">${data.time}</span>
            </div>
        </td>
        <td class="px-4 py-3 border-r border-slate-700/50">${statusBadge}</td>
        <td class="px-4 py-3 text-slate-400 border-r border-slate-700/50">${coordText}</td>
        <td class="px-4 py-3 text-right">
            <button class="text-blue-400 hover:text-blue-300 transition-colors" title="View Details">
                <i class="ph ph-eye"></i>
            </button>
        </td>
    `;
    
    tbody.prepend(tr);
    
    // Keep only last 10 rows to prevent infinite scroll
    while(tbody.children.length > 10) {
        tbody.removeChild(tbody.lastChild);
    }
}

async function fetchStats() {
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const stats = await response.json();
        
        // Counter Animation
        animateValue(document.getElementById("stat-pass"), parseInt(document.getElementById("stat-pass").innerText), stats.pass, 500);
        animateValue(document.getElementById("stat-defect"), parseInt(document.getElementById("stat-defect").innerText), stats.defect, 500);
        
    } catch(err) {
        console.error("Error fetching stats:", err);
    }
}

function animateValue(obj, start, end, duration) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        obj.innerHTML = Math.floor(progress * (end - start) + start);
        if (progress < 1) {
            window.requestAnimationFrame(step);
        }
    };
    window.requestAnimationFrame(step);
}

function downloadReport() {
    window.location.href = `${API_BASE}/report/download`;
}
