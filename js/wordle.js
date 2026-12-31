/* ==========================================================================
   The Legend of Zelda Hub — js/wordle.js
   Zelda-themed Wordle clone: guess character/item/location words (4–8 letters),
   keyboard support, color-coded feedback, win/loss tracker.
   ========================================================================== */
(function () {
  'use strict';

  var WORDS_BY_LENGTH = {
    4: ['LINK','ZORA','IMPA','DEKU','NAYR','DINO','FARO','RUTO','SARI','MOON'],
    5: ['ZELDA','GANON','EPONA','KOROK','SHEIK','SWORD','MIDNA','FAIRY','ARROW',
        'BOOTS','TUNIC','MASKS','BOMBS','NAYRU','FAROR','LIGHT','SHARD','LOFTS',
        'DINRA','FIEND'],
    6: ['HYLIAN','DEMISE','TINGLE','SHEIKH','BOMBER','SHADOW','LIGHTS','ARROWS',
        'GORONS','KOKIRI','HYRULE','NABORU'],
    7: ['HYLIANS','SHEIKHS','FAIRIES','BOMBERS','SHADOWS','MASTERS','DEMISES',
        'TINGLES','HYRULES'],
    8: ['DEKUTREE','MASTERSW','CALAMITY','GUARDIAN','CHAMPION','HYRULES']
  };

  var ROWS = 6;
  var target = '';
  var guesses = [];
  var current = '';
  var gameOver = false;
  var won = false;

  var stats = {
    played: 0, wins: 0, losses: 0, streak: 0, maxStreak: 0,
    dist: { 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0, fail: 0 }
  };

  var els = {
    board: document.getElementById('wordle-board'),
    status: document.getElementById('wordle-status'),
    msg: document.getElementById('wordle-msg'),
    newGame: document.getElementById('wordle-new-game'),
    wins: document.getElementById('wl-wins'),
    losses: document.getElementById('wl-losses'),
    streak: document.getElementById('wl-streak'),
    maxStreak: document.getElementById('wl-max'),
    played: document.getElementById('wl-played')
  };

  function init() {
    var lengths = Object.keys(WORDS_BY_LENGTH).map(Number);
    var len = lengths[Math.floor(Math.random() * lengths.length)];
    var list = WORDS_BY_LENGTH[len];
    target = list[Math.floor(Math.random() * list.length)];
    guesses = []; current = ''; gameOver = false; won = false;
    // set grid columns dynamically
    els.board.style.gridTemplateColumns = 'repeat(' + target.length + ', 48px)';
    renderBoard();
    renderKeys();
    updateStatus();
    els.msg.classList.remove('show');
  }

  function updateStatus() {
    els.status.textContent = 'Guess the Zelda word — ' + target.length + ' letters, ' + ROWS + ' tries.';
  }

  function renderBoard() {
    els.board.innerHTML = '';
    var cols = target.length;
    for (var r = 0; r < ROWS; r++) {
      for (var c = 0; c < cols; c++) {
        var cell = document.createElement('div');
        cell.className = 'wordle-cell';
        cell.dataset.r = r; cell.dataset.c = c;
        if (r < guesses.length) {
          cell.textContent = guesses[r][c];
          var state = guesses[r + '_state' + c];
          if (state) cell.dataset.state = state;
        } else if (r === guesses.length && c < current.length) {
          cell.textContent = current[c];
        }
        els.board.appendChild(cell);
      }
    }
    // focus class on current row
    document.querySelectorAll('.wordle-cell').forEach(function (cell) {
      cell.classList.toggle('active', +cell.dataset.r === guesses.length && !gameOver);
    });
  }

  function renderKeys() {
    document.querySelectorAll('.wordle-kb button').forEach(function (btn) {
      var key = btn.dataset.key;
      var state = keyStates[key];
      btn.className = '';
      if (state === 'correct') btn.classList.add('key-correct');
      else if (state === 'present') btn.classList.add('key-present');
      else if (state === 'absent') btn.classList.add('key-absent');
    });
  }

  var keyStates = {};

  function keyStatePriority(a, b) {
    var order = { absent: 0, present: 1, correct: 2 };
    return order[a] >= order[b] ? a : b;
  }

  function evaluate(guess) {
    var res = Array(target.length).fill('absent');
    var counts = {};
    target.split('').forEach(function (ch) { counts[ch] = (counts[ch] || 0) + 1; });
    for (var i = 0; i < target.length; i++) {
      if (guess[i] === target[i]) { res[i] = 'correct'; counts[guess[i]]--; }
    }
    for (var j = 0; j < target.length; j++) {
      if (res[j] !== 'correct' && counts[guess[j]] > 0) {
        res[j] = 'present'; counts[guess[j]]--;
      }
    }
    return res;
  }

  function submitGuess() {
    if (gameOver || current.length !== target.length) return;
    var guess = current;
    var states = evaluate(guess);
    guesses.push(guess);
    for (var i = 0; i < target.length; i++) guesses[guesses.length - 1 + '_state' + i] = states[i];

    // reveal cells with a small delay
    states.forEach(function (state, i) {
      setTimeout(function () {
        var cell = els.board.querySelector('[data-r="' + (guesses.length - 1) + '"][data-c="' + i + '"]');
        if (cell) { cell.textContent = guess[i]; cell.dataset.state = state; }
      }, i * 120);
    });

    setTimeout(function () {
      states.forEach(function (state, chIdx) {
        var key = guess[chIdx];
        keyStates[key] = keyStatePriority(state, keyStates[key] || 'absent');
      });
      renderKeys();

      if (guess === target) {
        endGame(true);
      } else if (guesses.length === ROWS) {
        endGame(false);
      } else {
        current = ''; renderBoard();
      }
    }, target.length * 120 + 120);
  }

  function endGame(winner) {
    gameOver = true; won = winner;
    stats.played++;
    if (winner) {
      stats.wins++; stats.streak++;
      if (stats.streak > stats.maxStreak) stats.maxStreak = stats.streak;
      stats.dist[guesses.length]++;
      showMsg('SOLVED! The word was ' + target + '.', 'win');
      els.status.textContent = 'You solved it in ' + guesses.length + ' try' + (guesses.length > 1 ? 's' : '') + '!';
    } else {
      stats.losses++; stats.streak = 0;
      stats.dist.fail++;
      showMsg('Out of guesses. The word was ' + target + '.', 'lose');
      els.status.textContent = 'Better luck next time — the word was ' + target + '.';
    }
    saveStats(); renderStats(); renderBoard(); revealAnswer();
  }

  function revealAnswer() {
    // show full target on last row cells if lost (already revealed by reveal loop)
  }

  function showMsg(text, type) {
    els.msg.textContent = text;
    els.msg.className = 'wordle-msg ' + type + ' show';
    setTimeout(function () { els.msg.classList.remove('show'); }, 2200);
  }

  function saveStats() {
    try { localStorage.setItem('wordle_stats', JSON.stringify(stats)); } catch (e) {}
    try { localStorage.setItem('wordle_target', target); } catch (e) {}
  }

  function loadStats() {
    try { var s = JSON.parse(localStorage.getItem('wordle_stats') || 'null'); if (s) stats = s; } catch (e) {}
    renderStats();
  }

  function renderStats() {
    els.wins.textContent = stats.wins;
    els.losses.textContent = stats.losses;
    els.streak.textContent = stats.streak;
    els.maxStreak.textContent = stats.maxStreak;
    els.played.textContent = stats.played;
  }

  function handleKey(key) {
    if (gameOver) return;
    key = key.toUpperCase();
    if (/^[A-Z]$/.test(key) && current.length < target.length) {
      current += key; renderBoard();
    } else if (key === 'BACKSPACE') {
      current = current.slice(0, -1); renderBoard();
    } else if (key === 'ENTER') {
      submitGuess();
    }
  }

  document.addEventListener('keydown', function (e) {
    var k = e.key;
    if (k.length === 1 && /^[a-zA-Z]$/.test(k)) { handleKey(k); e.preventDefault(); }
    else if (k === 'Backspace') { handleKey('BACKSPACE'); e.preventDefault(); }
    else if (k === 'Enter') { handleKey('ENTER'); e.preventDefault(); }
  });

  document.getElementById('wordle-kb').addEventListener('click', function (e) {
    var btn = e.target.closest('button');
    if (!btn || !btn.dataset.key) return;
    var k = btn.dataset.key;
    if (k === 'ENTER') handleKey('ENTER');
    else if (k === 'BACK') handleKey('BACKSPACE');
    else handleKey(k);
  });

  els.newGame.addEventListener('click', init);

  // stats markup is rendered by HTML; just load stats on start
  loadStats();
  init();
})();
