const translations = {
  en: {
    title: "29 Card Game",
    team1: "Team 1",
    team2: "Team 2",
    phase: "Phase",
    turn: "Turn",
    bid: "Highest Bid",
    trump: "Trump",
    bidding: "Bidding",
    bidInput: "Bid Value (17-29)",
    trumpSelect: "Select Trump",
    trick: "Current Trick",
    hand: "Your Hand",
    log: "Game Log",
    restart: "Restart Round",
  },
  np: {
    title: "२९ तास खेल",
    team1: "टोली १",
    team2: "टोली २",
    phase: "चरण",
    turn: "पालो",
    bid: "सबैभन्दा ठूलो बोल",
    trump: "हुकुम",
    bidding: "बोल",
    bidInput: "बोल मान (१७-२९)",
    trumpSelect: "हुकुम छान्नुहोस्",
    trick: "हालको ट्रिक",
    hand: "तपाईंको हात",
    log: "खेल लग",
    restart: "राउन्ड पुनः सुरु",
  },
};

const suitEmoji = { S: "♠", H: "♥", D: "♦", C: "♣" };
let lang = localStorage.getItem("game29_lang") || "en";
let state = null;
const defaultProfiles = {
  P0: { name: "ajaya", country: "Nepal", photo: "" },
  P1: { name: "arbin", country: "Nepal", photo: "" },
  P2: { name: "deepe", country: "Nepal", photo: "" },
  P3: { name: "mudu", country: "Nepal", photo: "" },
};
let profiles = JSON.parse(localStorage.getItem("game29_profiles") || "null") || defaultProfiles;

function translate() {
  const t = translations[lang];
  document.getElementById("titleText").textContent = t.title;
  document.getElementById("teamOneText").textContent = t.team1;
  document.getElementById("teamTwoText").textContent = t.team2;
  document.getElementById("phaseLabel").textContent = t.phase;
  document.getElementById("turnLabel").textContent = t.turn;
  document.getElementById("bidLabel").textContent = t.bid;
  document.getElementById("trumpLabel").textContent = t.trump;
  document.getElementById("biddingTitle").textContent = t.bidding;
  document.getElementById("bidInputLabel").textContent = t.bidInput;
  document.getElementById("trumpTitle").textContent = t.trumpSelect;
  document.getElementById("trickTitle").textContent = t.trick;
  document.getElementById("yourHandTitle").textContent = t.hand;
  document.getElementById("logTitle").textContent = t.log;
  document.getElementById("restartBtn").textContent = t.restart;
  document.getElementById("languageBtn").textContent = lang.toUpperCase();
}

function cardText(cardValue) {
  const parts = cardValue.split("-");
  return `${parts[0]}${suitEmoji[parts[1]]}`;
}

function getPlayerName(playerId) {
  return profiles[playerId]?.name || state.player_names[playerId] || playerId;
}

function updateTeamNameLabels() {
  if (!state || !state.team_of) {
    return;
  }
  const teamOnePlayers = Object.entries(state.team_of)
    .filter(([, team]) => Number(team) === 0)
    .map(([pid]) => profiles[pid]?.name || pid);
  const teamTwoPlayers = Object.entries(state.team_of)
    .filter(([, team]) => Number(team) === 1)
    .map(([pid]) => profiles[pid]?.name || pid);
  const teamOneName = teamOnePlayers.join(" + ");
  const teamTwoName = teamTwoPlayers.join(" + ");
  document.getElementById("teamOneText").textContent = teamOneName;
  document.getElementById("teamTwoText").textContent = teamTwoName;
}

function renderPlayerProfiles() {
  const holder = document.getElementById("playerCards");
  holder.innerHTML = "";
  ["P0", "P1", "P2", "P3"].forEach((pid) => {
    const card = document.createElement("div");
    card.className = "player-card";
    const photo = profiles[pid]?.photo
      ? profiles[pid].photo
      : "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='80' height='80'%3E%3Crect width='100%25' height='100%25' fill='%23173f30'/%3E%3Ctext x='50%25' y='56%25' font-size='28' text-anchor='middle' fill='white'%3E%F0%9F%91%A4%3C/text%3E%3C/svg%3E";
    card.innerHTML = `
      <img class="player-photo" src="${photo}" alt="${profiles[pid]?.name || pid}">
      <div>
        <div class="player-name">${profiles[pid]?.name || pid}</div>
        <div class="player-country">${profiles[pid]?.country || "-"}</div>
      </div>
    `;
    holder.appendChild(card);
  });
}

function loadProfileInputs() {
  ["P0", "P1", "P2", "P3"].forEach((pid) => {
    document.getElementById(`name_${pid}`).value = profiles[pid]?.name || "";
    document.getElementById(`country_${pid}`).value = profiles[pid]?.country || "";
  });
}

function saveProfiles() {
  ["P0", "P1", "P2", "P3"].forEach((pid) => {
    profiles[pid] = profiles[pid] || {};
    profiles[pid].name = document.getElementById(`name_${pid}`).value.trim() || pid;
    profiles[pid].country = document.getElementById(`country_${pid}`).value.trim() || "-";
  });
  localStorage.setItem("game29_profiles", JSON.stringify(profiles));
  renderPlayerProfiles();
  render();
}

function bindPhotoInputs() {
  ["P0", "P1", "P2", "P3"].forEach((pid) => {
    const input = document.getElementById(`photo_${pid}`);
    input.addEventListener("change", () => {
      const file = input.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        profiles[pid] = profiles[pid] || {};
        profiles[pid].photo = reader.result;
        localStorage.setItem("game29_profiles", JSON.stringify(profiles));
        renderPlayerProfiles();
      };
      reader.readAsDataURL(file);
    });
  });
}

function setControlsVisibility() {
  document.getElementById("biddingControls").classList.toggle(
    "hidden",
    !(state.phase === "bidding" && state.bidding_turn === "P0")
  );
  document.getElementById("trumpControls").classList.toggle(
    "hidden",
    !(state.phase === "select_trump" && state.current_turn === "P0")
  );
}

function render() {
  if (!state) return;
  updateTeamNameLabels();
  document.getElementById("phaseValue").textContent = state.phase;
  document.getElementById("turnValue").textContent = getPlayerName(state.current_turn);
  document.getElementById("bidValue").textContent =
    state.highest_bid > 0
      ? `${state.highest_bid} (${state.highest_bidder ? getPlayerName(state.highest_bidder) : "-"})`
      : "-";
  document.getElementById("trumpValue").textContent = state.trump_suit ? suitEmoji[state.trump_suit] : "-";
  document.getElementById("scoreTeamOne").textContent = `${state.match_score["0"]} (${state.round_points["0"]})`;
  document.getElementById("scoreTeamTwo").textContent = `${state.match_score["1"]} (${state.round_points["1"]})`;

  const trickCards = document.getElementById("trickCards");
  trickCards.innerHTML = "";
  state.current_trick.forEach((item) => {
    const div = document.createElement("div");
    div.className = "card";
    div.textContent = `${getPlayerName(item.player)}: ${cardText(item.card)}`;
    trickCards.appendChild(div);
  });

  const handCards = document.getElementById("handCards");
  handCards.innerHTML = "";
  state.human_hand.forEach((card) => {
    const div = document.createElement("button");
    const playable = state.human_legal_cards.includes(card);
    div.className = `card ${playable ? "playable" : "not-playable"}`;
    div.textContent = cardText(card);
    div.disabled = !playable;
    div.addEventListener("click", () => sendAction({ action: "play", card }));
    handCards.appendChild(div);
  });

  const gameLog = document.getElementById("gameLog");
  gameLog.innerHTML = "";
  state.messages.forEach((msg) => {
    const li = document.createElement("li");
    li.textContent = msg;
    gameLog.appendChild(li);
  });

  setControlsVisibility();
}

async function fetchState() {
  const res = await fetch("/api/state/");
  const data = await res.json();
  if (data.ok) {
    state = data.state;
    render();
  }
}

async function sendAction(payload) {
  const res = await fetch("/api/action/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  state = data.state;
  render();
}

async function restartRound() {
  const res = await fetch("/api/restart/", { method: "POST" });
  const data = await res.json();
  state = data.state;
  render();
}

document.getElementById("bidBtn").addEventListener("click", () => {
  const value = Number(document.getElementById("bidInput").value);
  sendAction({ action: "bid", value });
});
document.getElementById("passBtn").addEventListener("click", () => sendAction({ action: "pass" }));
document.querySelectorAll(".suit-btn").forEach((button) => {
  button.addEventListener("click", () => sendAction({ action: "select_trump", suit: button.dataset.suit }));
});
document.getElementById("restartBtn").addEventListener("click", restartRound);
document.getElementById("languageBtn").addEventListener("click", () => {
  lang = lang === "en" ? "np" : "en";
  localStorage.setItem("game29_lang", lang);
  translate();
  render();
});
document.getElementById("saveProfilesBtn").addEventListener("click", saveProfiles);

translate();
loadProfileInputs();
bindPhotoInputs();
renderPlayerProfiles();
fetchState();
