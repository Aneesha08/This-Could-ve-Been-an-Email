import {
  GRID_SIZE,
  TICK_MS,
  createInitialState,
  queueDirection,
  setStatus,
  stepGame
} from "./snake-game.js";

const board = document.querySelector("#board");
const score = document.querySelector("#score");
const status = document.querySelector("#status");
const toggleButton = document.querySelector("#toggle-button");
const restartButton = document.querySelector("#restart-button");
const dpadButtons = document.querySelectorAll("[data-direction]");

const cells = [];
let gameState = createInitialState();
let timerId = null;

buildBoard();
render();

document.addEventListener("keydown", handleKeydown);
toggleButton.addEventListener("click", handleToggle);
restartButton.addEventListener("click", restartGame);
dpadButtons.forEach((button) => {
  button.addEventListener("click", () => {
    handleDirection(button.dataset.direction);
  });
});

function buildBoard() {
  for (let index = 0; index < GRID_SIZE * GRID_SIZE; index += 1) {
    const cell = document.createElement("div");
    cell.className = "cell";
    cell.setAttribute("role", "gridcell");
    board.appendChild(cell);
    cells.push(cell);
  }
}

function render() {
  cells.forEach((cell) => {
    cell.className = "cell";
  });

  gameState.snake.forEach((segment, index) => {
    const cell = getCell(segment.x, segment.y);
    cell.classList.add("cell--snake");

    if (index === 0) {
      cell.classList.add("cell--head");
    }
  });

  if (gameState.food) {
    getCell(gameState.food.x, gameState.food.y).classList.add("cell--food");
  }

  score.textContent = String(gameState.score);
  status.textContent = getStatusMessage(gameState.status);
  toggleButton.textContent = getToggleLabel(gameState.status);
}

function tick() {
  gameState = stepGame(gameState);
  render();

  if (gameState.status === "over" || gameState.status === "won") {
    stopTimer();
  }
}

function handleKeydown(event) {
  const keyMap = {
    ArrowUp: "up",
    ArrowDown: "down",
    ArrowLeft: "left",
    ArrowRight: "right",
    w: "up",
    W: "up",
    s: "down",
    S: "down",
    a: "left",
    A: "left",
    d: "right",
    D: "right"
  };

  if (event.code === "Space") {
    event.preventDefault();
    handleToggle();
    return;
  }

  const nextDirection = keyMap[event.key];
  if (!nextDirection) {
    return;
  }

  event.preventDefault();
  handleDirection(nextDirection);
}

function handleDirection(nextDirection) {
  gameState = queueDirection(gameState, nextDirection);

  if (gameState.status === "idle") {
    gameState = setStatus(gameState, "running");
    startTimer();
  }

  render();
}

function handleToggle() {
  if (gameState.status === "running") {
    gameState = setStatus(gameState, "paused");
    stopTimer();
    render();
    return;
  }

  if (gameState.status === "over" || gameState.status === "won") {
    gameState = setStatus(createInitialState(), "running");
    startTimer();
    render();
    return;
  }

  gameState = setStatus(gameState, "running");
  startTimer();
  render();
}

function restartGame() {
  stopTimer();
  gameState = createInitialState();
  render();
}

function startTimer() {
  stopTimer();
  timerId = window.setInterval(tick, TICK_MS);
}

function stopTimer() {
  if (timerId !== null) {
    window.clearInterval(timerId);
    timerId = null;
  }
}

function getCell(x, y) {
  return cells[(y * GRID_SIZE) + x];
}

function getStatusMessage(currentStatus) {
  switch (currentStatus) {
    case "running":
      return "Snake is moving. Eat food and avoid walls or yourself.";
    case "paused":
      return "Paused. Press Start or space to continue.";
    case "over":
      return "Game over. Press Restart or Start to play again.";
    case "won":
      return "You filled the board. Press Restart to play again.";
    default:
      return "Press Start or use the arrow keys to begin.";
  }
}

function getToggleLabel(currentStatus) {
  switch (currentStatus) {
    case "running":
      return "Pause";
    case "paused":
      return "Resume";
    case "over":
    case "won":
      return "Play Again";
    default:
      return "Start";
  }
}
