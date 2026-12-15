<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>RetinaAI | Dashboard – Glassmorphism</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:opsz,wght@14..32,400;14..32,500;14..32,600;14..32,700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0-beta3/css/all.min.css">
  <style>
    * { margin:0; padding:0; box-sizing:border-box; font-family:'Inter',sans-serif; }

    body {
      background:#0b1110;
      min-height:100vh;
      display:flex;
      flex-direction:column;
      padding:1.2rem;
      color:#f1f229;
    }

    /* ===== TOP HEADER BAR ===== */
    .topbar {
      display:flex;
      align-items:center;
      justify-content:space-between;
      background:rgba(17,28,48,0.6);
      backdrop-filter:blur(14px);
      -webkit-backdrop-filter:blur(14px);
      border:1px solid rgba(79,195,247,0.2);
      border-radius:1.6rem;
      padding:0.9rem 1.8rem;
      margin-bottom:1.2rem;
      box-shadow:0 10px 25px -10px rgba(0,0,0,0.6);
      animation:fadeSlideIn 0.5s ease;
      max-width:1400px;
      width:100%;
      margin-left:auto;
      margin-right:auto;
    }
    .topbar-left {
      display:flex; align-items:center; gap:0.8rem;
      font-weight:700; font-size:1.25rem; color:#f1f229;
    }
    .topbar-left i { color:#4fc3f7; font-size:1.5rem; }
    .topbar-left .tag {
      font-size:0.65rem; font-weight:600; letter-spacing:1px;
      background:rgba(79,195,247,0.15);
      border:1px solid rgba(79,195,247,0.3);
      color:#4fc3f7;
      padding:0.2rem 0.6rem; border-radius:20px; margin-left:0.4rem;
      text-transform:uppercase;
    }
    .topbar-right {
      display:flex; align-items:center; gap:1.2rem;
      font-size:0.85rem; color:#a9c4da; font-weight:500;
    }
    .topbar-right i {
      color:#4fc3f7; margin-right:0.35rem;
    }
    .status-dot {
      display:inline-block; width:8px; height:8px; border-radius:50%;
      background:#4fc3f7; margin-right:0.4rem;
      box-shadow:0 0 8px #4fc3f7;
      animation:blink 2s infinite;
    }

    /* ===== APP LAYOUT ===== */
    .app-glass {
      max-width:1400px;
      width:100%;
      margin:0 auto;
      background:rgba(11,17,16,0.65);
      backdrop-filter:blur(12px);
      -webkit-backdrop-filter:blur(12px);
      border-radius:2.2rem;
      box-shadow:0 25px 40px -15px rgba(0,0,0,0.6), inset 0 0 0 1px rgba(255,255,255,0.05);
      padding:1.8rem 2rem;
      display:flex;
      gap:2rem;
      border:1px solid rgba(255,255,255,0.08);
      animation:fadeSlideIn 0.6s cubic-bezier(0.23,1,0.32,1);
      flex:1;
    }

    /* SIDEBAR */
    .sidebar {
      width:260px; flex-shrink:0;
      background:rgba(17,28,48,0.75);
      backdrop-filter:blur(10px);
      -webkit-backdrop-filter:blur(10px);
      border-radius:2rem;
      padding:1.6rem 1.2rem;
      border:1px solid rgba(255,255,255,0.06);
      box-shadow:0 8px 20px rgba(0,0,0,0.5);
      display:flex; flex-direction:column;
    }
    .logo-area {
      display:flex; align-items:center; gap:0.6rem;
      font-size:1.6rem; font-weight:700; color:#f1f229;
      margin-bottom:0.4rem; letter-spacing:-0.02em;
    }
    .logo-area i { color:#4fc3f7; font-size:2rem; }
    .caption {
      font-size:0.75rem; color:#a0b8d0; letter-spacing:0.3px;
      margin-bottom:1.6rem; font-weight:400;
      border-left:2px solid #4fc3f7; padding-left:0.8rem;
    }
    .nav-item {
      display:flex; align-items:center; gap:0.9rem;
      padding:0.85rem 1rem; border-radius:1.5rem;
      margin-bottom:0.3rem; font-weight:500; color:#d0e2f2;
      transition:all 0.2s ease; cursor:pointer;
      border:1px solid transparent; background:transparent;
    }
    .nav-item i { font-size:1.2rem; width:1.8rem; color:#7aa5c2; transition:color 0.2s; }
    .nav-item:hover {
      background:rgba(79,195,247,0.08);
      border-color:rgba(79,195,247,0.2);
      color:#f1f229;
    }
    .nav-item.active {
      background:rgba(79,195,247,0.15);
      border-color:#4fc3f7;
      color:#f1f229;
      box-shadow:0 4px 12px rgba(79,195,247,0.2);
    }
    .nav-item.active i { color:#f1f229; }
    .divider {
      height:1px;
      background:linear-gradient(90deg,transparent,rgba(79,195,247,0.3),transparent);
      margin:1.4rem 0;
    }

    /* MAIN */
    .main-content {
      flex:1; display:flex; flex-direction:column; gap:1.8rem; min-width:0;
    }

    /* HERO */
    .hero {
      background:linear-gradient(120deg,rgba(21,52,91,0.85),rgba(23,76,99,0.85));
      backdrop-filter:blur(4px);
      -webkit-backdrop-filter:blur(4px);
      padding:2rem 2.5rem; border-radius:2rem;
      border:1px solid rgba(79,195,247,0.25);
      box-shadow:0 15px 30px -10px rgba(0,0,0,0.6);
      transition:transform 0.3s ease, box-shadow 0.3s ease;
      animation:gentleGlow 6s infinite alternate;
    }
    .hero:hover {
      transform:translateY(-3px);
      box-shadow:0 22px 35px -12px rgba(79,195,247,0.3);
      border-color:rgba(79,195,247,0.5);
    }
    .hero h1 {
      font-size:2.8rem; font-weight:700; letter-spacing:-0.02em;
      color:#f1f229; text-shadow:0 0 12px rgba(241,242,41,0.4);
      display:flex; align-items:center; gap:0.6rem;
    }
    .hero h1 i { color:#4fc3f7; font-size:2.6rem; }
    .hero h3 {
      font-weight:500; font-size:1.3rem; color:#b8d8f0;
      margin:0.5rem 0 0.8rem; letter-spacing:-0.01em;
    }
    .hero p { color:#cfdfee; font-weight:400; max-width:70%; line-height:1.5; font-size:0.98rem; }

    /* SUBHEADER */
    .subheader {
      font-size:1.2rem; font-weight:600; color:#f1f229;
      letter-spacing:-0.01em; display:flex; align-items:center; gap:0.7rem;
      margin-bottom:0.25rem; border-left:4px solid #4fc3f7; padding-left:1rem;
    }

    /* METRICS */
    .metrics-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:1.5rem; }
    .metric-card {
      background:rgba(23,36,58,0.75);
      backdrop-filter:blur(6px);
      -webkit-backdrop-filter:blur(6px);
      padding:1.6rem 1.2rem; border-radius:1.8rem;
      border:1px solid rgba(79,195,247,0.2);
      box-shadow:0 8px 18px -6px rgba(0,0,0,0.5);
      transition:all 0.25s ease; text-align:center;
      animation:cardRise 0.5s ease backwards;
    }
    .metric-card:nth-child(1){animation-delay:0.05s;}
    .metric-card:nth-child(2){animation-delay:0.15s;}
    .metric-card:nth-child(3){animation-delay:0.25s;}
    .metric-card:hover {
      border-color:#4fc3f7;
      background:rgba(30,48,75,0.85);
      box-shadow:0 12px 24px -8px rgba(79,195,247,0.3);
      transform:scale(1.02);
    }
    .metric-label {
      font-size:0.9rem; text-transform:uppercase; letter-spacing:1px;
      color:#92b3d1; font-weight:500; margin-bottom:0.6rem;
    }
    .metric-value {
      font-size:2.2rem; font-weight:700; color:#f1f229;
      text-shadow:0 0 10px rgba(241,242,41,0.3); line-height:1.2; word-break:break-word;
    }
    .metric-value small { font-size:1rem; font-weight:400; color:#b0cde0; margin-left:4px; }

    /* STEPS */
    .steps-grid { display:grid; grid-template-columns:repeat(3,1fr); gap:1.5rem; }
    .step-card {
      background:rgba(23,36,58,0.6);
      backdrop-filter:blur(5px);
      -webkit-backdrop-filter:blur(5px);
      padding:1.6rem 1.4rem; border-radius:1.8rem;
      border:1px solid rgba(79,195,247,0.15);
      transition:all 0.25s ease; display:flex; flex-direction:column; gap:0.6rem;
    }
    .step-card:hover {
      border-color:#4fc3f7;
      background:rgba(30,48,75,0.8);
      transform:translateY(-4px);
      box-shadow:0 16px 24px -10px rgba(79,195,247,0.25);
    }
    .step-num {
      font-size:1.6rem; font-weight:700; color:#4fc3f7;
      letter-spacing:-0.02em; display:flex; align-items:center; gap:0.5rem;
    }
    .step-num i { font-size:1.8rem; color:#f1f229; }
    .step-text { font-size:1rem; color:#ccdef0; font-weight:400; line-height:1.4; }

    /* CATEGORIES */
    .categories-grid { display:flex; flex-wrap:wrap; gap:0.8rem; margin-top:0.4rem; }
    .category-pill {
      background:rgba(23,36,58,0.75);
      backdrop-filter:blur(4px);
      -webkit-backdrop-filter:blur(4px);
      border:1px solid rgba(79,195,247,0.25);
      padding:0.75rem 1.4rem; border-radius:3rem;
      font-weight:500; color:#d4e6f5;
      transition:all 0.2s ease; display:flex; align-items:center; gap:0.7rem;
      cursor:pointer; font-size:0.95rem;
    }
    .category-pill i { color:#4fc3f7; font-size:0.8rem; }
    .category-pill:hover {
      background:rgba(79,195,247,0.15);
      border-color:#4fc3f7;
      color:#f1f229;
      transform:scale(1.02);
      box-shadow:0 6px 12px rgba(0,0,0,0.3);
    }
    .grade-badge {
      background:rgba(79,195,247,0.2); border-radius:20px;
      padding:0.15rem 0.6rem; font-size:0.7rem; font-weight:600;
      color:#4fc3f7; margin-left:0.2rem;
    }

    /* WARNING */
    .warning-glass {
      background:rgba(255,193,7,0.08);
      backdrop-filter:blur(4px);
      -webkit-backdrop-filter:blur(4px);
      border:1px solid rgba(255,193,7,0.35);
      border-radius:2rem; padding:1rem 1.8rem;
      color:#ffd966; font-weight:400; font-size:0.92rem;
      display:flex; align-items:center; gap:1rem;
      margin-top:0.5rem; animation:subtlePulse 4s infinite alternate;
    }
    .warning-glass i { font-size:1.3rem; color:#ffb347; }

    /* ===== FOOTER ===== */
    .footer {
      max-width:1400px;
      width:100%;
      margin:1.2rem auto 0;
      background:rgba(17,28,48,0.55);
      backdrop-filter:blur(14px);
      -webkit-backdrop-filter:blur(14px);
      border:1px solid rgba(79,195,247,0.18);
      border-radius:1.6rem;
      padding:1rem 1.8rem;
      display:flex;
      align-items:center;
      justify-content:space-between;
      font-size:0.8rem;
      color:#8aa9c2;
      box-shadow:0 -8px 25px -12px rgba(0,0,0,0.5);
      animation:fadeSlideIn 0.7s ease;
    }
    .footer-left { display:flex; align-items:center; gap:0.6rem; }
    .footer-left i { color:#4fc3f7; }
    .footer-right { display:flex; gap:1.4rem; }
    .footer-right a {
      color:#8aa9c2; text-decoration:none; transition:color 0.2s;
      display:flex; align-items:center; gap:0.35rem;
    }
    .footer-right a:hover { color:#f1f229; }
    .footer-right a i { color:#4fc3f7; }

    /* ANIMATIONS */
    @keyframes fadeSlideIn { 0%{opacity:0;transform:translateY(20px);} 100%{opacity:1;transform:translateY(0);} }
    @keyframes cardRise { 0%{opacity:0;transform:translateY(15px);} 100%{opacity:1;transform:translateY(0);} }
    @keyframes gentleGlow {
      0%{box-shadow:0 15px 30px -10px rgba(0,0,0,0.6);}
      100%{box-shadow:0 15px 35px -8px rgba(79,195,247,0.25);}
    }
    @keyframes subtlePulse {
      0%{border-color:rgba(255,193,7,0.25);}
      100%{border-color:rgba(255,193,7,0.6);}
    }
    @keyframes blink {
      0%,100%{opacity:1;}
      50%{opacity:0.4;}
    }

    /* RESPONSIVE */
    @media (max-width:1100px) {
      .app-glass { flex-direction:column; padding:1.5rem; }
      .sidebar {
        width:100%; flex-direction:row; flex-wrap:wrap;
        align-items:center; justify-content:space-between;
      }
      .sidebar .logo-area,
      .sidebar .caption { width:auto; }
      .nav-item { flex:1 0 auto; justify-content:center; padding:0.6rem 1rem; }
      .divider { display:none; }
      .hero p { max-width:100%; }
    }
    @media (max-width:700px) {
      .metrics-grid, .steps-grid { grid-template-columns:1fr; }
      .hero h1 { font-size:2rem; }
      .sidebar { flex-direction:column; align-items:stretch; }
      .nav-item { justify-content:flex-start; }
      .topbar { flex-direction:column; gap:0.6rem; align-items:flex-start; }
      .topbar-right { flex-wrap:wrap; }
      .footer { flex-direction:column; gap:0.8rem; align-items:flex-start; }
    }
  </style>
</head>
<body>

  <!-- ===== HEADER BAR ===== -->
  <header class="topbar">
    <div class="topbar-left">
      <i class="fas fa-eye"></i> RetinaAI
      <span class="tag">Dashboard</span>
    </div>
    <div class="topbar-right">
      <span><span class="status-dot"></span>Model: EfficientNetB0</span>
      <span><i class="fas fa-layer-group"></i>5 Grades</span>
      <span><i class="fas fa-user-circle"></i>Research</span>
    </div>
  </header>

  <!-- ===== APP GLASS CONTAINER ===== -->
  <div class="app-glass">
    <!-- SIDEBAR -->
    <div class="sidebar">
      <div class="logo-area">
        <i class="fas fa-eye"></i> RetinaAI
      </div>
      <div class="caption">AI-Powered Retinal Analysis</div>

      <div class="nav-item active">
        <i class="fas fa-home"></i> Dashboard
      </div>
      <div class="nav-item">
        <i class="fas fa-microscope"></i> Image Prediction
      </div>
      <div class="nav-item">
        <i class="fas fa-chart-bar"></i> Analytics
      </div>
      <div class="nav-item">
        <i class="fas fa-brain"></i> Model Information
      </div>
      <div class="nav-item">
        <i class="fas fa-info-circle"></i> About Project
      </div>
      <div class="nav-item">
        <i class="fas fa-history"></i> Prediction History
      </div>
      <div class="divider"></div>
      <div style="font-size:0.7rem; color:#5d7a94; margin-top:auto; text-align:center; padding-top:1rem;">
        <i class="fas fa-shield-alt"></i> research prototype
      </div>
    </div>

    <!-- MAIN -->
    <div class="main-content">
      <div class="hero">
        <h1><i class="fas fa-eye"></i> Welcome to RetinaAI</h1>
        <h3>Diabetic Retinopathy Detection System</h3>
        <p>Analyze retinal fundus images using a deep learning model based on EfficientNetB0.</p>
      </div>

      <div>
        <div class="subheader"><i class="fas fa-chart-pie"></i> Project Overview</div>
        <div class="metrics-grid">
          <div class="metric-card">
            <div class="metric-label">Classification Grades</div>
            <div class="metric-value">5</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Test Accuracy</div>
            <div class="metric-value">56.29<small>%</small></div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Architecture</div>
            <div class="metric-value" style="font-size:1.8rem;">EfficientNetB0</div>
          </div>
        </div>
      </div>

      <div>
        <div class="subheader"><i class="fas fa-cogs"></i> How RetinaAI Works</div>
        <div class="steps-grid">
          <div class="step-card">
            <div class="step-num"><i class="fas fa-cloud-upload-alt"></i> 01</div>
            <div class="step-text">Upload a retinal fundus image.</div>
          </div>
          <div class="step-card">
            <div class="step-num"><i class="fas fa-brain"></i> 02</div>
            <div class="step-text">The trained AI model analyzes the image.</div>
          </div>
          <div class="step-card">
            <div class="step-num"><i class="fas fa-chart-line"></i> 03</div>
            <div class="step-text">View the predicted grade and probabilities.</div>
          </div>
        </div>
      </div>

      <div>
        <div class="subheader"><i class="fas fa-tags"></i> Classification Categories</div>
        <div class="categories-grid">
          <div class="category-pill"><i class="fas fa-circle"></i> No DR <span class="grade-badge">Grade 0</span></div>
          <div class="category-pill"><i class="fas fa-circle"></i> Mild DR <span class="grade-badge">Grade 1</span></div>
          <div class="category-pill"><i class="fas fa-circle"></i> Moderate DR <span class="grade-badge">Grade 2</span></div>
          <div class="category-pill"><i class="fas fa-circle"></i> Severe DR <span class="grade-badge">Grade 3</span></div>
          <div class="category-pill"><i class="fas fa-circle"></i> Proliferative DR <span class="grade-badge">Grade 4</span></div>
        </div>
      </div>

      <div class="warning-glass">
        <i class="fas fa-exclamation-triangle"></i>
        <span>Research prototype only. Predictions are not medical diagnoses and must not be used to make clinical decisions.</span>
      </div>
    </div>
  </div>

  <!-- ===== FOOTER ===== -->
  <footer class="footer">
    <div class="footer-left">
      <i class="fas fa-eye"></i>
      <span>© 2025 RetinaAI — AI-Based Diabetic Retinopathy Detection</span>
    </div>
    <div class="footer-right">
      <a href="#"><i class="fas fa-book"></i> Documentation</a>
      <a href="#"><i class="fas fa-code"></i> GitHub</a>
      <a href="#"><i class="fas fa-envelope"></i> Contact</a>
    </div>
  </footer>

</body>
</html>
