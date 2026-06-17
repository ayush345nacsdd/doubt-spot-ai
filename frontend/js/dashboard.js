// ================= TAB SWITCHING =================
const tabs = document.querySelectorAll(".tab");
const tabContents = document.querySelectorAll(".tab-content");

tabs.forEach(tab => {
    tab.addEventListener("click", () => {
        tabs.forEach(t => t.classList.remove("active"));
        tabContents.forEach(c => c.classList.remove("active"));

        tab.classList.add("active");
        const target = tab.getAttribute("data-tab");

        document.getElementById(target)?.classList.add("active");
    });
});


// ================= LOAD =================
window.addEventListener("DOMContentLoaded", loadDashboardData);


// ================= MAIN =================
function loadDashboardData() {
    try {
        const lectureText = localStorage.getItem("lectureText") || "";
        const doubts = JSON.parse(localStorage.getItem("doubts") || "[]");
        const analysis = JSON.parse(localStorage.getItem("analysis") || "{}");
        const suggestions = JSON.parse(localStorage.getItem("suggestions") || "{}");

        if (!lectureText) {
            console.warn("⚠ No lecture data");
            return;
        }

        // 🔥 FIXED: use correct function
        renderAnalysis(analysis);

        updateDoubts(groupDoubts(doubts));
        updateSuggestions(suggestions);

    } catch (err) {
        console.error("❌ Dashboard Error:", err);
    }
}


// ================= ANALYSIS TRANSFORM =================
// (kept as-is, but no longer used)
function transformAnalysis(analysis) {
    const scores = analysis?.scores || {};
    const flags = analysis?.flags || {};

    const confusionScore =
        (scores.not_clear || 0) +
        (scores.too_fast || 0) +
        (scores.too_complex || 0);

    const confusionPercent = Math.min(Math.round(confusionScore * 33), 100);

    return {
        confusion: confusionPercent,
        confusionStatus:
            confusionPercent > 70 ? "High" :
            confusionPercent > 40 ? "Moderate" : "Low",

        depth: 100 - confusionPercent,
        depthStatus:
            confusionPercent < 40 ? "Good" :
            confusionPercent < 70 ? "Average" : "Needs Improvement",

        topics: ["Live Lecture Analysis"]
    };
}


// ================= ANALYSIS UI =================
// (kept as-is, but no longer used)
function updateAnalysis(data) {
    document.getElementById("confusionPercent").innerText = data.confusion + "%";
    document.getElementById("confusionStatus").innerText = data.confusionStatus;

    document.getElementById("depthPercent").innerText = data.depth + "%";
    document.getElementById("depthStatus").innerText = data.depthStatus;

    const container = document.getElementById("topicsContainer");
    if (!container) return;

    container.innerHTML = "";

    data.topics.forEach(topic => {
        const span = document.createElement("span");
        span.classList.add("topic");
        span.innerText = topic;
        container.appendChild(span);
    });
}


// ================= DOUBTS =================
function groupDoubts(doubts) {
    const grouped = {
        beginner: [],
        intermediate: [],
        advanced: []
    };

    doubts.forEach(d => {
        if (!d.level) return;

        const level = d.level.toLowerCase();

        if (level.includes("beginner")) grouped.beginner.push(d.question);
        else if (level.includes("intermediate")) grouped.intermediate.push(d.question);
        else if (level.includes("advanced")) grouped.advanced.push(d.question);
    });

    return grouped;
}

function updateDoubts(data) {
    renderList("beginnerDoubts", data.beginner);
    renderList("intermediateDoubts", data.intermediate);
    renderList("advancedDoubts", data.advanced);
}


// ================= SUGGESTIONS =================
function updateSuggestions(data) {
    renderList("confusionAlerts", data.confusionAlerts, true);
    renderList("missingConcepts", data.missingConcepts, true);
    renderList("skippedConcepts", data.skippedConcepts, true);
    renderList("teachingSuggestions", data.teachingTips, true);
}


// ================= RENDER =================
function renderList(id, items = [], isList = false) {
    const container = document.getElementById(id);
    if (!container) return;

    container.innerHTML = "";

    if (!items.length) {
        container.innerHTML = "<p>No data yet...</p>";
        return;
    }

    items.forEach(item => {
        const el = document.createElement(isList ? "li" : "p");
        el.innerText = item;
        container.appendChild(el);
    });
}


// ================= DOUBT UI =================
function renderDoubts(doubts) {
    const doubtContainer = document.getElementById("doubtContainer");

    if (!doubtContainer) return;

    doubtContainer.innerHTML = "";

    const grouped = { Beginner: [], Intermediate: [], Advanced: [] };

    doubts.forEach(d => {
        if (grouped[d.level]) {
            grouped[d.level].push(d.question);
        }
    });

    Object.keys(grouped).forEach(level => {
        if (!grouped[level].length) return;

        const section = document.createElement("div");
        section.innerHTML = `<h4>${level}</h4>`;

        grouped[level].forEach(q => {
            const card = document.createElement("div");
            card.className = "doubt-card";
            card.innerText = "❓ " + q;
            section.appendChild(card);
        });

        doubtContainer.appendChild(section);
    });
}

window.addEventListener("DOMContentLoaded", () => {
    const doubts = JSON.parse(localStorage.getItem("doubts") || "[]");
    renderDoubts(doubts);
});


// ================= RADIAL CHART =================
function createRadialBar(elementId, percentage, label) {
    const el = document.getElementById(elementId);
    if (!el) return;

    const radius = 70;
    const circumference = 2 * Math.PI * radius;
    const offset = circumference - (percentage / 100) * circumference;

    el.innerHTML = `
        <svg width="180" height="180">
            <circle cx="90" cy="90" r="${radius}" stroke="#eee" stroke-width="12" fill="none"/>
            <circle
                cx="90"
                cy="90"
                r="${radius}"
                stroke="url(#grad)"
                stroke-width="12"
                fill="none"
                stroke-dasharray="${circumference}"
                stroke-dashoffset="${offset}"
                stroke-linecap="round"
                transform="rotate(-90 90 90)"
            />
            <defs>
                <linearGradient id="grad">
                    <stop offset="0%" stop-color="#4facfe"/>
                    <stop offset="100%" stop-color="#43e97b"/>
                </linearGradient>
            </defs>
            <text x="50%" y="45%" text-anchor="middle" font-size="14" fill="#777">
                ${label}
            </text>
            <text x="50%" y="60%" text-anchor="middle" font-size="24" font-weight="bold">
                ${Math.round(percentage)}%
            </text>
        </svg>
    `;
}


// ================= ANALYSIS RENDER =================
function renderAnalysis(analysis) {
    console.log("📊 Dashboard Data:", analysis);

    if (!analysis || !analysis.scores) {
        console.log("❌ No analysis data found");
        return;
    }

    const scores = analysis.scores;

    const confusion =
        ((scores.not_clear || 0) + (scores.too_fast || 0)) / 2 * 100;

    const depth =
        (1 - ((scores.missing_examples || 0) + (scores.too_complex || 0)) / 2) * 100;

    document.getElementById("confusionPercent").innerText = Math.round(confusion) + "%";
    document.getElementById("depthPercent").innerText = Math.round(depth) + "%";

    document.getElementById("confusionStatus").innerText =
        confusion > 70 ? "High" : confusion > 40 ? "Medium" : "Low";

    document.getElementById("depthStatus").innerText =
        depth > 70 ? "Deep" : depth > 40 ? "Moderate" : "Shallow";

    createRadialBar("confusionChart", confusion, "Confusion");
    createRadialBar("depthChart", depth, "Depth");
}


// ================= NAV =================
function goHome() {
    window.location.href = "./index.html";
}

document.getElementById("homeBtn")?.addEventListener("click", goHome);
document.getElementById("homeLogo")?.addEventListener("click", goHome);