/* ==========================================================================
   The Legend of Zelda Hub — js/trivia.js
   Zelda Trivia Rush: timed 60-second multiple-choice quiz with Kokiri,
   Hylian, and Master Mode difficulty tiers, score tracker, and high scores.
   ========================================================================== */
(function () {
  'use strict';

  var QUESTIONS = [
    // ---------- Kokiri (easy) ----------
    { q: 'Who is the main hero of most Legend of Zelda games?', opts: ['Link', 'Zelda', 'Ganon', 'Impa'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'Series' },
    { q: "What is Link's fairy companion in Ocarina of Time called?", opts: ['Navi', 'Tatl', 'Midna', 'Fi'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'Ocarina of Time' },
    { q: "In Breath of the Wild, what is the name of the evil force threatening Hyrule?", opts: ['Calamity Ganon', 'Demise', "Majora's Mask", 'Zant'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'Breath of the Wild' },
    { q: 'Which item lets Link travel through time in Ocarina of Time?', opts: ['Ocarina of Time', 'Master Sword', 'Hookshot', 'Boomerang'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'Ocarina of Time' },
    { q: "What is Princess Zelda's pirate alter-ego in The Wind Waker?", opts: ['Tetra', 'Midna', 'Impa', 'Ruto'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'The Wind Waker' },
    { q: "What is the name of Link's horse in Ocarina of Time?", opts: ['Epona', 'Roach', 'Shadowfax', 'Agro'], ans: 0, diff: 'kokiri', cat: 'lore', game: 'Ocarina of Time' },

    // ---------- Hylian (medium) ----------
    { q: "Which imp from the Twilight Realm helps Link in Twilight Princess?", opts: ['Midna', 'Tatl', 'Navi', 'Fi'], ans: 0, diff: 'hylian', cat: 'lore', game: 'Twilight Princess' },
    { q: 'Which dragon boss guards the Fire Temple in Ocarina of Time?', opts: ['Volvagia', 'King Dodongo', 'Morpha', 'Bongo Bongo'], ans: 0, diff: 'hylian', cat: 'bosses', game: 'Ocarina of Time' },
    { q: "In Majora's Mask, how many days does Link have before the moon falls?", opts: ['3', '7', '1', '5'], ans: 0, diff: 'hylian', cat: 'lore', game: "Majora's Mask" },
    { q: 'What does the Master Sword traditionally seal away?', opts: ['Evil', 'The ocean', 'Time', 'Rain'], ans: 0, diff: 'hylian', cat: 'lore', game: 'Series' },
    { q: 'Which race lives in Zora\'s Domain?', opts: ['Zora', 'Goron', 'Rito', 'Gerudo'], ans: 0, diff: 'hylian', cat: 'lore', game: 'Ocarina of Time' },
    { q: "What is Ganondorf's beast form called in Twilight Princess?", opts: ['Beast Ganon', 'Dark Link', 'Majora', 'Demise'], ans: 0, diff: 'hylian', cat: 'bosses', game: 'Twilight Princess' },
    { q: 'Which enemy drags Link down in the Bottom of the Well?', opts: ['Dead Hand', 'ReDead', 'Wallmaster', 'Floormaster'], ans: 0, diff: 'hylian', cat: 'bosses', game: 'Ocarina of Time' },

    // ---------- Master (hard) ----------
    { q: "In Skyward Sword, what is the name of the Demon King whose curse binds Zelda's bloodline?", opts: ['Demise', 'Ghirahim', 'Malladus', 'Ganondorf'], ans: 0, diff: 'master', cat: 'lore', game: 'Skyward Sword' },
    { q: 'In The Wind Waker, which island is home to the Rito chieftain Komali?', opts: ['Dragon Roost Island', 'Forest Haven', 'Outset Island', 'Windfall Island'], ans: 0, diff: 'master', cat: 'lore', game: 'The Wind Waker' },
    { q: "In Skyward Sword, what is the land below the clouds called?", opts: ['The Surface', 'Hyrule', 'Lorule', 'Termina'], ans: 0, diff: 'master', cat: 'lore', game: 'Skyward Sword' },
    { q: 'Which song summons Epona in Ocarina of Time?', opts: ["Epona's Song", "Zelda's Lullaby", "Saria's Song", "Sun's Song"], ans: 0, diff: 'master', cat: 'lore', game: 'Ocarina of Time' },
    { q: "In Majora's Mask, which mask lets Link walk and swim underwater?", opts: ['Zora Mask', 'Goron Mask', 'Deku Mask', 'Mask of Scents'], ans: 0, diff: 'master', cat: 'lore', game: "Majora's Mask" },
    { q: 'The Running Man easter egg first appears in which Zelda game?', opts: ['Ocarina of Time', "Majora's Mask", 'The Wind Waker', 'Skyward Sword'], ans: 0, diff: 'master', cat: 'easter eggs', game: 'Ocarina of Time' },
    { q: "In A Link to the Past, what is the dark mirror of Hyrule called?", opts: ['The Dark World', 'Lorule', 'Termina', 'The Twilight Realm'], ans: 0, diff: 'master', cat: 'lore', game: 'A Link to the Past' }
  ];

  var TIER_LABELS = { kokiri: 'Kokiri', hylian: 'Hylian', master: 'Master Mode' };
  var TIME_LIMIT = 60;
  var QUESTIONS_PER_GAME = 10;

  var state = {
    tier: 'kokiri',
    questions: [],
    index: 0,
    score: 0,
    timeLeft: TIME_LIMIT,
    timerId: null,
    answered: false,
    gameActive: false
  };

  var els = {
    start: document.getElementById('trivia-start'),
    quiz: document.getElementById('trivia-quiz'),
    result: document.getElementById('trivia-result'),
    tierBtns: document.querySelectorAll('.tier-btn'),
    tierSelected: document.getElementById('trivia-tier-selected'),
    highScores: document.querySelectorAll('.trivia-high-score'),
    timer: document.getElementById('trivia-timer'),
    score: document.getElementById('trivia-score'),
    question: document.getElementById('trivia-question'),
    options: document.getElementById('trivia-options'),
    feedback: document.getElementById('trivia-feedback'),
    resultScore: document.getElementById('trivia-result-score'),
    resultHigh: document.getElementById('trivia-result-high'),
    resultMsg: document.getElementById('trivia-result-msg'),
    startBtn: document.getElementById('trivia-start-btn'),
    playAgain: document.getElementById('trivia-play-again')
  };

  function escapeHtml(text) {
    var div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function shuffle(array) {
    var a = array.slice(), i = a.length, t, j;
    while (i) { j = Math.floor(Math.random() * --i); t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }

  function highScoreKey(tier) { return 'trivia_high_' + tier; }
  function getHighScore(tier) {
    try { return parseInt(localStorage.getItem(highScoreKey(tier)) || '0', 10) || 0; } catch (e) { return 0; }
  }
  function setHighScore(tier, score) {
    try { localStorage.setItem(highScoreKey(tier), String(score)); } catch (e) {}
  }

  function renderHighScores() {
    els.highScores.forEach(function (el) {
      var tier = el.dataset.tier;
      el.textContent = getHighScore(tier);
    });
  }

  function selectTier(tier) {
    state.tier = tier;
    els.tierBtns.forEach(function (btn) {
      btn.classList.toggle('active', btn.dataset.tier === tier);
    });
    if (els.tierSelected) els.tierSelected.textContent = TIER_LABELS[tier];
    renderHighScores();
  }

  function startGame() {
    var pool = shuffle(QUESTIONS.filter(function (q) { return q.diff === state.tier; }));
    state.questions = pool.slice(0, QUESTIONS_PER_GAME);
    state.index = 0;
    state.score = 0;
    state.timeLeft = TIME_LIMIT;
    state.answered = false;
    state.gameActive = true;

    els.start.style.display = 'none';
    els.quiz.style.display = 'block';
    els.result.style.display = 'none';
    els.score.textContent = 'Score: 0';
    els.timer.textContent = 'Time: ' + TIME_LIMIT + 's';

    clearInterval(state.timerId);
    state.timerId = setInterval(tick, 1000);
    renderQuestion();
  }

  function tick() {
    state.timeLeft--;
    els.timer.textContent = 'Time: ' + state.timeLeft + 's';
    if (state.timeLeft <= 0) endGame();
  }

  function renderQuestion() {
    var q = state.questions[state.index];
    els.question.textContent = (state.index + 1) + '. ' + escapeHtml(q.q);
    els.options.innerHTML = '';
    q.opts.forEach(function (opt, i) {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.dataset.index = i;
      btn.textContent = (i + 1) + ') ' + escapeHtml(opt);
      btn.addEventListener('click', function () { handleAnswer(i); });
      els.options.appendChild(btn);
    });
    els.feedback.textContent = '';
    els.feedback.className = 'trivia-feedback';
    state.answered = false;
  }

  function handleAnswer(i) {
    if (state.answered || !state.gameActive) return;
    state.answered = true;
    var q = state.questions[state.index];
    var buttons = els.options.querySelectorAll('button');
    buttons.forEach(function (btn) { btn.disabled = true; });

    var correct = i === q.ans;
    if (correct) {
      state.score++;
      els.score.textContent = 'Score: ' + state.score;
      els.feedback.textContent = 'Correct!';
      els.feedback.className = 'trivia-feedback correct';
      buttons[q.ans].classList.add('correct');
    } else {
      els.feedback.textContent = 'Wrong — the answer was "' + escapeHtml(q.opts[q.ans]) + '".';
      els.feedback.className = 'trivia-feedback wrong';
      buttons[q.ans].classList.add('correct');
      buttons[i].classList.add('wrong');
    }

    setTimeout(nextQuestion, 1200);
  }

  function nextQuestion() {
    state.index++;
    if (state.index >= state.questions.length) {
      endGame();
    } else {
      renderQuestion();
    }
  }

  function endGame() {
    state.gameActive = false;
    clearInterval(state.timerId);
    els.quiz.style.display = 'none';
    els.result.style.display = 'block';

    var high = getHighScore(state.tier);
    var record = state.score > high;
    if (record) { setHighScore(state.tier, state.score); high = state.score; }

    els.resultScore.textContent = state.score + ' / ' + state.questions.length;
    els.resultHigh.textContent = 'High score (' + TIER_LABELS[state.tier] + '): ' + high;
    var pct = state.score / state.questions.length;
    var msg = pct === 1 ? 'Perfect! Truly Master Mode material!' :
              pct >= 0.7 ? 'Excellent work, hero of Hyrule!' :
              pct >= 0.4 ? 'Not bad — keep exploring Hyrule!' :
              'Time to sharpen your sword and try again!';
    if (record) msg += ' New high score!';
    els.resultMsg.textContent = msg;
    renderHighScores();
  }

  function resetQuizView() {
    els.start.style.display = 'block';
    els.quiz.style.display = 'none';
    els.result.style.display = 'none';
  }

  els.startBtn.addEventListener('click', startGame);
  els.playAgain.addEventListener('click', function () {
    resetQuizView();
    selectTier(state.tier);
  });

  els.tierBtns.forEach(function (btn) {
    btn.addEventListener('click', function () { selectTier(btn.dataset.tier); });
  });

  // boot
  selectTier('kokiri');
  renderHighScores();
  resetQuizView();
})();
