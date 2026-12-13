import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Snake 3D Arena — لعبة الثعبان ثلاثية الأبعاد",
    page_icon="🐍",
    layout="wide",
)

st.title("🐍 Snake 3D Arena —فهد ايمن - ساحة الثعبان ثلاثية الأبعاد")
st.caption(
    "تحكم بـ **W A S D** (أو **ص ش س ي**) • **Space** إيقاف مؤقت • **R** إعادة اللعب بعد الخسارة • **F** أو زر الزاوية لملء الشاشة."
)

col1, col2, col3, col4 = st.columns([1.4, 1.4, 1.2, 1.2])
with col1:
    bot_count = st.slider("عدد البوتات", min_value=1, max_value=12, value=6)
with col2:
    speed_level = st.slider("السرعة", min_value=1, max_value=10, value=6)
with col3:
    map_size = st.selectbox("حجم الساحة", [36, 48, 60], index=1)
with col4:
    camera_mode = st.selectbox(
        "الكاميرا",
        ["تتبع اللاعب (Follow)", "منظور واسع (Overview)"],
    )

is_follow_cam = "true" if "Follow" in camera_mode else "false"
step_ms = int(195 - (speed_level * 14))

game_html = f"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      width: 100%;
      height: 100%;
      margin: 0;
      padding: 0;
      overflow: hidden;
      background: #070c15;
      font-family: 'Segoe UI', Tahoma, sans-serif;
      user-select: none;
    }}
    #game-box {{
      position: relative;
      width: 100%;
      height: 100%;
      background: #070c15;
      outline: none;
    }}
    #game-box.expanded {{
      position: fixed !important;
      inset: 0 !important;
      width: 100vw !important;
      height: 100vh !important;
      z-index: 99999 !important;
    }}
    .top-left-controls {{
      position: absolute;
      top: 14px;
      left: 16px;
      z-index: 25;
      display: flex;
      gap: 8px;
    }}
    .icon-btn {{
      padding: 9px 13px;
      border-radius: 10px;
      border: 1px solid rgba(125, 211, 252, 0.4);
      background: rgba(15, 23, 42, 0.88);
      backdrop-filter: blur(8px);
      color: #f8fafc;
      font-size: 13px;
      font-weight: bold;
      cursor: pointer;
      transition: transform 0.12s ease, border-color 0.12s ease;
    }}
    .icon-btn:hover {{
      transform: scale(1.03);
      border-color: #38bdf8;
    }}
    #hud {{
      position: absolute;
      top: 14px;
      right: 16px;
      z-index: 20;
      background: rgba(15, 23, 42, 0.86);
      backdrop-filter: blur(8px);
      border: 1px solid rgba(148, 163, 184, 0.25);
      border-radius: 12px;
      padding: 12px 15px;
      color: #f8fafc;
      min-width: 225px;
    }}
    #hud-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-weight: bold;
      font-size: 15px;
      margin-bottom: 6px;
    }}
    #hud-sub {{
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: #94a3b8;
      margin-bottom: 8px;
      padding-bottom: 6px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
    }}
    .row {{
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      line-height: 1.7;
      color: #cbd5e1;
    }}
    .row.me {{
      color: #4ade80;
      font-weight: bold;
    }}
    .dot {{
      display: inline-block;
      width: 9px;
      height: 9px;
      border-radius: 50%;
      margin-left: 6px;
    }}
    #minimap-box {{
      position: absolute;
      bottom: 16px;
      left: 16px;
      z-index: 20;
      background: rgba(15, 23, 42, 0.88);
      border: 1px solid rgba(125, 211, 252, 0.35);
      border-radius: 12px;
      padding: 8px;
    }}
    #minimap-label {{
      color: #94a3b8;
      font-size: 11px;
      text-align: center;
      margin-bottom: 4px;
    }}
    #minimap {{
      display: block;
      border-radius: 6px;
      background: #09111e;
    }}
    #pad {{
      position: absolute;
      bottom: 16px;
      right: 16px;
      z-index: 25;
      display: grid;
      grid-template-columns: repeat(3, 44px);
      gap: 6px;
      direction: ltr;
    }}
    .pad-btn {{
      height: 40px;
      border-radius: 8px;
      border: 1px solid rgba(125, 211, 252, 0.35);
      background: rgba(15, 23, 42, 0.88);
      color: #f8fafc;
      font-weight: bold;
      cursor: pointer;
    }}
    .pad-btn:active {{
      background: #22c55e;
      color: #052e16;
    }}
    #overlay, #error-box {{
      position: absolute;
      inset: 0;
      z-index: 40;
      background: rgba(7, 12, 21, 0.86);
      backdrop-filter: blur(4px);
      display: none;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #fff;
      text-align: center;
      padding: 20px;
    }}
    #overlay h1 {{
      color: #f87171;
      font-size: 36px;
      margin-bottom: 8px;
    }}
    #overlay p {{
      color: #cbd5e1;
      margin-bottom: 18px;
      font-size: 18px;
    }}
    #retry-btn {{
      padding: 12px 26px;
      border-radius: 10px;
      border: none;
      background: #22c55e;
      color: #052e16;
      font-size: 16px;
      font-weight: bold;
      cursor: pointer;
    }}
    #retry-btn:hover {{
      background: #4ade80;
    }}
  </style>
</head>
<body>
  <div id="game-box" tabindex="0">
    <div class="top-left-controls">
      <button id="fs-btn" type="button" class="icon-btn" onclick="toggleExpand()">⛶ ملء الشاشة</button>
      <button id="sound-btn" type="button" class="icon-btn" onclick="toggleSound()">🔊 الصوت</button>
    </div>

    <div id="hud">
      <div id="hud-top">
        <div>🟢 نقاطك: <span id="score">0</span></div>
        <div id="state">▶️ نشط</div>
      </div>
      <div id="hud-sub">
        <span>أفضل نتيجة: <strong id="best">0</strong></span>
        <span id="boost-tag"></span>
      </div>
      <div id="board"></div>
    </div>

    <div id="minimap-box">
      <div id="minimap-label">الرادار</div>
      <canvas id="minimap" width="144" height="144"></canvas>
    </div>

    <div id="pad">
      <div></div>
      <button type="button" class="pad-btn" onclick="steer('UP')">W</button>
      <div></div>
      <button type="button" class="pad-btn" onclick="steer('LEFT')">A</button>
      <button type="button" class="pad-btn" onclick="steer('DOWN')">S</button>
      <button type="button" class="pad-btn" onclick="steer('RIGHT')">D</button>
    </div>

    <div id="overlay">
      <h1>💥 انتهت الجولة!</h1>
      <p id="final-score">نقاطك: 0</p>
      <button id="retry-btn" type="button" onclick="resetPlayer()">🔄 إعادة اللعب (R)</button>
    </div>

    <div id="error-box">
      <h2>تعذّر تشغيل المشهد ثلاثي الأبعاد (3D)</h2>
      <p id="error-detail">تأكد من توفر اتصال الإنترنت لتحميل Three.js أو تفعيل WebGL في المتصفح.</p>
    </div>
  </div>

  <script src="https://unpkg.com/three@0.128.0/build/three.min.js"></script>
  <script src="https://unpkg.com/three@0.128.0/examples/js/controls/OrbitControls.js"></script>

  <script>
    const GRID = {map_size};
    const BOT_COUNT = {bot_count};
    const BASE_STEP_MS = {step_ms};
    const FOLLOW_CAM = {is_follow_cam};
    const HALF = Math.floor(GRID / 2);
    const FOOD_COUNT = Math.max(22, Math.floor((GRID * GRID) / 75));

    const box = document.getElementById("game-box");
    const errBox = document.getElementById("error-box");
    const errDetail = document.getElementById("error-detail");

    function showError(msg) {{
      errDetail.innerText = msg;
      errBox.style.display = "flex";
    }}

    box.addEventListener("pointerdown", () => box.focus());
    window.addEventListener("load", () => box.focus());

    // مؤثرات صوتية بسيطة عبر Web Audio API
    let soundEnabled = true;
    let audioCtx = null;
    function playTone(freq, duration = 0.09, type = "sine") {{
      if (!soundEnabled) return;
      try {{
        const Ctx = window.AudioContext || window.webkitAudioContext;
        if (!Ctx) return;
        if (!audioCtx) audioCtx = new Ctx();
        if (audioCtx.state === "suspended") audioCtx.resume();
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = type;
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0.08, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + duration);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + duration);
      }} catch (_) {{}}
    }}

    window.toggleSound = function() {{
      soundEnabled = !soundEnabled;
      document.getElementById("sound-btn").innerText = soundEnabled ? "🔊 الصوت" : "🔇 مكتوم";
    }};

    let isExpanded = false;
    let camera = null;
    let renderer = null;
    let paused = false;

    function handleResize() {{
      if (!camera || !renderer) return;
      const w = box.clientWidth || window.innerWidth;
      const h = box.clientHeight || window.innerHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    }}

    function syncFullscreenLabel() {{
      const nativeFs = !!(document.fullscreenElement || document.webkitFullscreenElement);
      const active = nativeFs || isExpanded;
      document.getElementById("fs-btn").innerText = active ? "🗗 تصغير الشاشة" : "⛶ ملء الشاشة";
      handleResize();
    }}

    window.toggleExpand = function(forceExit = false) {{
      const nativeFs = document.fullscreenElement || document.webkitFullscreenElement;
      if (forceExit) {{
        if (nativeFs) {{
          if (document.exitFullscreen) document.exitFullscreen().catch(() => {{}});
          else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
        }}
        isExpanded = false;
        box.classList.remove("expanded");
        syncFullscreenLabel();
        return;
      }}

      if (nativeFs) {{
        if (document.exitFullscreen) document.exitFullscreen().catch(() => {{}});
        else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
        isExpanded = false;
        box.classList.remove("expanded");
        syncFullscreenLabel();
        return;
      }}

      // التبديل المباشر للتوسيع داخل الصفحة مع محاولة Fullscreen أصلية إن أمكن
      isExpanded = !isExpanded;
      box.classList.toggle("expanded", isExpanded);
      syncFullscreenLabel();

      if (isExpanded) {{
        const req = box.requestFullscreen || box.webkitRequestFullscreen;
        if (req) {{
          try {{
            const p = req.call(box);
            if (p && typeof p.catch === "function") p.catch(() => {{}});
          }} catch (_) {{}}
        }}
      }}
      box.focus();
    }};

    window.togglePause = function() {{
      paused = !paused;
      const el = document.getElementById("state");
      if (el) el.innerText = paused ? "⏸️ متوقف" : "▶️ نشط";
    }};

    document.addEventListener("fullscreenchange", syncFullscreenLabel);
    document.addEventListener("webkitfullscreenchange", syncFullscreenLabel);
    window.addEventListener("resize", handleResize);

    if (typeof THREE === "undefined") {{
      showError("لم يتم تحميل مكتبة Three.js من الشبكة. تحقق من الاتصال أو جرّب تحديث الصفحة.");
    }} else {{
      const testCanvas = document.createElement("canvas");
      const gl = testCanvas.getContext("webgl") || testCanvas.getContext("experimental-webgl");
      if (!gl) {{
        showError("المتصفح لا يدعم WebGL أو أنه معطّل في إعدادات المتصفح.");
      }} else {{
        startArena();
      }}
    }}

    function startArena() {{
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x070c15);
      scene.fog = new THREE.FogExp2(0x070c15, 0.0095);

      const w0 = box.clientWidth || window.innerWidth;
      const h0 = box.clientHeight || window.innerHeight;
      camera = new THREE.PerspectiveCamera(50, w0 / h0, 0.1, 600);
      camera.position.set(0, 22, 24);

      renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: "high-performance" }});
      renderer.setSize(w0, h0);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      box.appendChild(renderer.domElement);

      const controls = THREE.OrbitControls ? new THREE.OrbitControls(camera, renderer.domElement) : null;
      if (controls) {{
        controls.enableDamping = true;
        controls.maxPolarAngle = Math.PI / 2.12;
      }}

      scene.add(new THREE.HemisphereLight(0xbae6fd, 0x13261e, 0.7));
      const sunLight = new THREE.DirectionalLight(0xfff7ed, 1.05);
      sunLight.position.set(GRID * 0.5, GRID * 0.9, GRID * 0.45);
      sunLight.castShadow = true;
      sunLight.shadow.mapSize.width = 2048;
      sunLight.shadow.mapSize.height = 2048;
      const b = GRID * 0.65;
      sunLight.shadow.camera.left = -b;
      sunLight.shadow.camera.right = b;
      sunLight.shadow.camera.top = b;
      sunLight.shadow.camera.bottom = -b;
      sunLight.shadow.bias = -0.0005;
      scene.add(sunLight);

      const floor = new THREE.Mesh(
        new THREE.BoxGeometry(GRID, 0.7, GRID),
        new THREE.MeshStandardMaterial({{ color: 0x12241d, roughness: 0.85 }})
      );
      floor.position.y = -0.35;
      floor.receiveShadow = true;
      scene.add(floor);

      const gridHelper = new THREE.GridHelper(GRID, GRID, 0x1e3a5f, 0x1a2a38);
      gridHelper.position.y = 0.01;
      scene.add(gridHelper);

      const borderMat = new THREE.MeshStandardMaterial({{
        color: 0x38bdf8,
        emissive: 0x0284c7,
        emissiveIntensity: 0.35,
        roughness: 0.35
      }});
      const thick = 0.45;
      const height = 0.8;
      [
        [GRID + thick * 2, height, thick, 0, height / 2 - 0.1, -GRID / 2 - thick / 2],
        [GRID + thick * 2, height, thick, 0, height / 2 - 0.1, GRID / 2 + thick / 2],
        [thick, height, GRID, -GRID / 2 - thick / 2, height / 2 - 0.1, 0],
        [thick, height, GRID, GRID / 2 + thick / 2, height / 2 - 0.1, 0]
      ].forEach(p => {{
        const m = new THREE.Mesh(new THREE.BoxGeometry(p[0], p[1], p[2]), borderMat);
        m.position.set(p[3], p[4], p[5]);
        m.castShadow = true;
        scene.add(m);
      }});

      const segGeo = new THREE.BoxGeometry(0.86, 0.86, 0.86);
      const playerHeadMat = new THREE.MeshStandardMaterial({{ color: 0x16a34a, roughness: 0.25 }});
      const playerBodyMat = new THREE.MeshStandardMaterial({{ color: 0x4ade80, roughness: 0.35 }});

      const normalFoodGeo = new THREE.OctahedronGeometry(0.4, 0);
      const normalFoodMat = new THREE.MeshStandardMaterial({{
        color: 0xf43f5e,
        emissive: 0xe11d48,
        emissiveIntensity: 0.45
      }});

      const goldFoodGeo = new THREE.OctahedronGeometry(0.5, 1);
      const goldFoodMat = new THREE.MeshStandardMaterial({{
        color: 0xfacc15,
        emissive: 0xeab308,
        emissiveIntensity: 0.65
      }});

      const BOTS_META = [
        {{ name: "Bot Viper", head: 0xe11d48, body: 0xfb7185, css: "#fb7185" }},
        {{ name: "Bot Cobalt", head: 0x2563eb, body: 0x60a5fa, css: "#60a5fa" }},
        {{ name: "Bot Amber", head: 0xd97706, body: 0xfbbf24, css: "#fbbf24" }},
        {{ name: "Bot Violet", head: 0x9333ea, body: 0xc084fc, css: "#c084fc" }},
        {{ name: "Bot Cyan", head: 0x0891b2, body: 0x22d3ee, css: "#22d3ee" }},
        {{ name: "Bot Coral", head: 0xdb2777, body: 0xf472b6, css: "#f472b6" }},
        {{ name: "Bot Lime", head: 0x65a30d, body: 0xa3e635, css: "#a3e635" }},
        {{ name: "Bot Ember", head: 0xea580c, body: 0xfb923c, css: "#fb923c" }},
        {{ name: "Bot Indigo", head: 0x4f46e5, body: 0x818cf8, css: "#818cf8" }},
        {{ name: "Bot Teal", head: 0x0d9488, body: 0x2dd4bf, css: "#2dd4bf" }},
        {{ name: "Bot Rose", head: 0xbe123c, body: 0xfda4af, css: "#fda4af" }},
        {{ name: "Bot Sky", head: 0x0369a1, body: 0x7dd3fc, css: "#7dd3fc" }}
      ];

      const DIRS = [
        {{ x: 0, z: -1 }},
        {{ x: 0, z: 1 }},
        {{ x: -1, z: 0 }},
        {{ x: 1, z: 0 }}
      ];

      let foods = [];
      let foodMeshes = [];
      let particles = [];
      let player = null;
      let bots = [];
      let bestScore = 0;
      let boostUntil = 0;
      let lastStep = 0;
      let prevTime = 0;

      function isOpposite(a, b) {{
        return a.x === -b.x && a.z === -b.z;
      }}

      window.steer = function(dirName) {{
        if (!player || !player.alive || paused) return;
        const map = {{
          UP: {{ x: 0, z: -1 }},
          DOWN: {{ x: 0, z: 1 }},
          LEFT: {{ x: -1, z: 0 }},
          RIGHT: {{ x: 1, z: 0 }}
        }};
        const target = map[dirName];
        if (!target) return;
        const lastQueued = player.queue.length > 0 ? player.queue[player.queue.length - 1] : player.dir;
        if (target.x === lastQueued.x && target.z === lastQueued.z) return;
        if (isOpposite(target, lastQueued)) return;
        if (player.queue.length < 3) player.queue.push(target);
      }};

      function inside(pt) {{
        return pt.x >= -HALF && pt.x < GRID - HALF && pt.z >= -HALF && pt.z < GRID - HALF;
      }}

      function occupied(x, z, ignore = null) {{
        const all = [player, ...bots].filter(s => s && s.alive && s !== ignore);
        return all.some(s => s.segments.some(seg => seg.x === x && seg.z === z));
      }}

      function freeSpot() {{
        for (let i = 0; i < 300; i++) {{
          const x = Math.floor(Math.random() * GRID) - HALF;
          const z = Math.floor(Math.random() * GRID) - HALF;
          if (!occupied(x, z)) return {{ x, z }};
        }}
        return {{ x: 0, z: 0 }};
      }}

      function spawnBurst(x, z, colorHex, count = 12) {{
        const geo = new THREE.SphereGeometry(0.11, 8, 8);
        const mat = new THREE.MeshBasicMaterial({{ color: colorHex }});
        for (let i = 0; i < count; i++) {{
          const m = new THREE.Mesh(geo, mat);
          m.position.set(x, 0.5, z);
          scene.add(m);
          const ang = Math.random() * Math.PI * 2;
          const spd = 1.5 + Math.random() * 3.5;
          particles.push({{
            mesh: m,
            vx: Math.cos(ang) * spd,
            vy: 2 + Math.random() * 3,
            vz: Math.sin(ang) * spd,
            life: 1
          }});
        }}
      }}

      function createFoodItem(isGold = false) {{
        const pos = freeSpot();
        const gold = isGold || Math.random() < 0.16;
        const item = {{ x: pos.x, z: pos.z, gold }};
        const mesh = new THREE.Mesh(gold ? goldFoodGeo : normalFoodGeo, gold ? goldFoodMat : normalFoodMat);
        mesh.position.set(pos.x, 0.45, pos.z);
        mesh.castShadow = true;
        scene.add(mesh);
        return {{ item, mesh }};
      }}

      function initFoods() {{
        foodMeshes.forEach(m => scene.remove(m));
        foodMeshes = [];
        foods = [];
        for (let i = 0; i < FOOD_COUNT; i++) {{
          const created = createFoodItem(i === 0);
          foods.push(created.item);
          foodMeshes.push(created.mesh);
        }}
      }}

      function makeSnake(name, pos, dir, headMat, bodyMat, css, isBot) {{
        return {{
          name,
          segments: [
            {{ x: pos.x, z: pos.z }},
            {{ x: pos.x - dir.x, z: pos.z - dir.z }},
            {{ x: pos.x - dir.x * 2, z: pos.z - dir.z * 2 }}
          ],
          meshes: [],
          dir: {{ ...dir }},
          nextDir: {{ ...dir }},
          queue: [],
          headMat,
          bodyMat,
          css,
          score: 0,
          alive: true,
          isBot
        }};
      }}

      function syncMeshes(s) {{
        s.meshes.forEach(m => scene.remove(m));
        s.meshes = [];
        if (!s.alive) return;
        s.segments.forEach((seg, idx) => {{
          const m = new THREE.Mesh(segGeo, idx === 0 ? s.headMat : s.bodyMat);
          m.position.set(seg.x, 0.44, seg.z);
          m.castShadow = true;
          scene.add(m);
          s.meshes.push(m);
        }});
      }}

      function spawnBot(idx) {{
        const meta = BOTS_META[idx % BOTS_META.length];
        const pos = freeSpot();
        const d = DIRS[Math.floor(Math.random() * DIRS.length)];
        const bot = makeSnake(
          meta.name,
          pos,
          d,
          new THREE.MeshStandardMaterial({{ color: meta.head, roughness: 0.25 }}),
          new THREE.MeshStandardMaterial({{ color: meta.body, roughness: 0.35 }}),
          meta.css,
          true
        );
        syncMeshes(bot);
        return bot;
      }}

      window.resetPlayer = function() {{
        if (player) player.meshes.forEach(m => scene.remove(m));
        const pos = freeSpot();
        player = makeSnake("أنت", pos, {{ x: 1, z: 0 }}, playerHeadMat, playerBodyMat, "#4ade80", false);
        syncMeshes(player);
        boostUntil = 0;
        document.getElementById("score").innerText = "0";
        document.getElementById("overlay").style.display = "none";
        updateBoard();
        box.focus();
      }};

      function initWorld() {{
        initFoods();
        window.resetPlayer();
        bots.forEach(b => b.meshes.forEach(m => scene.remove(m)));
        bots = Array.from({{ length: BOT_COUNT }}, (_, i) => spawnBot(i));
        updateBoard();
      }}

      function chooseBotDir(bot) {{
        const h = bot.segments[0];
        const valid = DIRS.filter(d => {{
          if (isOpposite(d, bot.dir)) return false;
          const nx = h.x + d.x;
          const nz = h.z + d.z;
          return inside({{ x: nx, z: nz }}) && !occupied(nx, nz);
        }});
        if (!valid.length) return bot.dir;

        let target = foods[0];
        let bestD = Infinity;
        for (const f of foods) {{
          const weight = f.gold ? 0.65 : 1.0;
          const dist = (Math.abs(f.x - h.x) + Math.abs(f.z - h.z)) * weight;
          if (dist < bestD) {{ bestD = dist; target = f; }}
        }}

        let best = valid[0];
        let bestScore = Infinity;
        for (const d of valid) {{
          const s = Math.abs(target.x - (h.x + d.x)) + Math.abs(target.z - (h.z + d.z)) + Math.random() * 1.25;
          if (s < bestScore) {{ bestScore = s; best = d; }}
        }}
        return best;
      }}

      function moveSnake(s, now) {{
        if (!s || !s.alive) return;
        if (s.queue && s.queue.length > 0) {{
          s.nextDir = s.queue.shift();
        }}
        s.dir = s.nextDir;
        const h = s.segments[0];
        const nh = {{ x: h.x + s.dir.x, z: h.z + s.dir.z }};

        if (!inside(nh) || occupied(nh.x, nh.z)) {{
          spawnBurst(h.x, h.z, s.css, 16);
          s.alive = false;
          s.meshes.forEach(m => scene.remove(m));
          s.meshes = [];
          if (!s.isBot) {{
            playTone(170, 0.25, "sawtooth");
            document.getElementById("final-score").innerText = `نقاطك: $${{s.score}}`;
            document.getElementById("overlay").style.display = "flex";
          }} else {{
            const idx = bots.indexOf(s);
            setTimeout(() => {{ if (idx !== -1) bots[idx] = spawnBot(idx); }}, 2000);
          }}
          return;
        }}

        s.segments.unshift(nh);
        const fIdx = foods.findIndex(f => f.x === nh.x && f.z === nh.z);
        if (fIdx !== -1) {{
          const eaten = foods[fIdx];
          const pts = eaten.gold ? 30 : 10;
          s.score += pts;
          spawnBurst(nh.x, nh.z, eaten.gold ? 0xfacc15 : 0xf43f5e, eaten.gold ? 16 : 10);
          if (!s.isBot) {{
            playTone(eaten.gold ? 780 : 560, 0.09, "triangle");
            document.getElementById("score").innerText = s.score;
            if (s.score > bestScore) {{
              bestScore = s.score;
              document.getElementById("best").innerText = bestScore;
            }}
            if (eaten.gold) boostUntil = now + 4500;
          }}
          scene.remove(foodMeshes[fIdx]);
          const rep = createFoodItem(false);
          foods[fIdx] = rep.item;
          foodMeshes[fIdx] = rep.mesh;
        }} else {{
          s.segments.pop();
        }}
        syncMeshes(s);
      }}

      function updateBoard() {{
        const top = [player, ...bots].filter(Boolean).sort((a, b) => b.score - a.score).slice(0, 6);
        document.getElementById("board").innerHTML = top.map((item, i) => `
          <div class="row ${{!item.isBot ? "me" : ""}}">
            <span><span class="dot" style="background:${{item.css}}"></span>${{i + 1}}. ${{item.name}}${{item.alive ? "" : " (خرج)"}}</span>
            <strong>$${{item.score}}</strong>
          </div>
        `).join("");
      }}

      const mini = document.getElementById("minimap");
      const mctx = mini.getContext("2d");
      function drawMinimap() {{
        const scale = mini.width / GRID;
        mctx.clearRect(0, 0, mini.width, mini.height);

        foods.forEach(f => {{
          mctx.fillStyle = f.gold ? "#facc15" : "#f43f5e";
          mctx.fillRect((f.x + HALF) * scale, (f.z + HALF) * scale, Math.max(2.5, scale), Math.max(2.5, scale));
        }});

        bots.forEach(b => {{
          if (!b.alive) return;
          mctx.fillStyle = b.css;
          b.segments.forEach(seg => {{
            mctx.fillRect((seg.x + HALF) * scale, (seg.z + HALF) * scale, Math.max(3, scale), Math.max(3, scale));
          }});
        }});

        if (player && player.alive) {{
          mctx.fillStyle = "#4ade80";
          player.segments.forEach((seg, idx) => {{
            const sz = idx === 0 ? Math.max(4.5, scale * 1.35) : Math.max(3, scale);
            mctx.fillRect((seg.x + HALF) * scale, (seg.z + HALF) * scale, sz, sz);
          }});
        }}
      }}

      function onKey(e) {{
        const k = (e.key || "").toLowerCase();
        const code = e.code || "";

        const isSpace = code === "Space" || k === " ";
        const isFKey = code === "KeyF" || k === "f" || k === "ف";
        const isEsc = code === "Escape" || k === "escape";
        const isRKey = code === "KeyR" || k === "r" || k === "ق";

        if (
          isSpace || isFKey || isRKey ||
          ["w", "a", "s", "d", "ص", "ش", "س", "ي", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k) ||
          ["KeyW", "KeyA", "KeyS", "KeyD"].includes(code)
        ) {{
          e.preventDefault();
          e.stopPropagation();
        }}

        if (isEsc && isExpanded) {{
          window.toggleExpand(true);
          return;
        }}

        if (isFKey) {{
          window.toggleExpand();
          return;
        }}

        if (isSpace) {{
          window.togglePause();
          return;
        }}

        if (isRKey && player && !player.alive) {{
          window.resetPlayer();
          return;
        }}

        if (k === "w" || k === "ص" || code === "KeyW" || k === "arrowup") window.steer("UP");
        else if (k === "s" || k === "س" || code === "KeyS" || k === "arrowdown") window.steer("DOWN");
        else if (k === "a" || k === "ش" || code === "KeyA" || k === "arrowleft") window.steer("LEFT");
        else if (k === "d" || k === "ي" || code === "KeyD" || k === "arrowright") window.steer("RIGHT");
      }}

      window.addEventListener("keydown", onKey, true);
      document.addEventListener("keydown", onKey, true);
      try {{
        if (window.parent && window.parent.document) {{
          window.parent.document.addEventListener("keydown", onKey, true);
        }}
      }} catch (_) {{}}

      initWorld();

      function animate(now) {{
        requestAnimationFrame(animate);
        const dt = prevTime ? Math.min((now - prevTime) / 1000, 0.05) : 0.016;
        prevTime = now;

        const hasBoost = now < boostUntil;
        document.getElementById("boost-tag").innerText = hasBoost ? "⚡ تعزيز سرعة" : "";
        const activeStep = hasBoost ? Math.max(65, Math.floor(BASE_STEP_MS * 0.72)) : BASE_STEP_MS;

        if (!paused && now - lastStep >= activeStep) {{
          lastStep = now;
          bots.forEach(b => {{ if (b.alive) {{ b.nextDir = chooseBotDir(b); moveSnake(b, now); }} }});
          if (player && player.alive) moveSnake(player, now);
          updateBoard();
        }}

        for (let i = particles.length - 1; i >= 0; i--) {{
          const p = particles[i];
          p.life -= dt * 2.2;
          if (p.life <= 0) {{
            scene.remove(p.mesh);
            particles.splice(i, 1);
            continue;
          }}
          p.vy -= 9.8 * dt;
          p.mesh.position.x += p.vx * dt;
          p.mesh.position.y += p.vy * dt;
          p.mesh.position.z += p.vz * dt;
          p.mesh.scale.setScalar(Math.max(0.05, p.life));
        }}

        foodMeshes.forEach((fm, idx) => {{
          const isGold = foods[idx] && foods[idx].gold;
          fm.position.y = (isGold ? 0.55 : 0.45) + Math.sin(now * 0.005 + idx) * 0.12;
          fm.rotation.y += isGold ? 0.06 : 0.03;
        }});

        if (FOLLOW_CAM && player && player.alive && player.segments.length > 0) {{
          const head = player.segments[0];
          const desired = new THREE.Vector3(head.x, 15, head.z + 16);
          camera.position.lerp(desired, 0.07);
          if (controls) controls.target.lerp(new THREE.Vector3(head.x, 0, head.z), 0.12);
          else camera.lookAt(head.x, 0, head.z);
        }}

        drawMinimap();
        if (controls) controls.update();
        renderer.render(scene, camera);
      }}

      requestAnimationFrame(animate);
    }}
  </script>
</body>
</html>
"""

components.html(game_html, height=700)