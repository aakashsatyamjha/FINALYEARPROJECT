# 1. Frontend Setup, Architecture & Backend Connection Guide
## FoodGuard AI — Complete Frontend Technical Reference

---

## 1. Overview & Tech Stack
The FoodGuard AI frontend is a Single-Page Application (SPA) built with **React 19**, **Vite 8**, and **TailwindCSS v4**. It provides camera-based barcode scanning, label image upload/OCR, multi-pillar safety dashboards, regulatory comparisons, and client-side PDF audit generation.

| Package / Tool | Version | Purpose |
| :--- | :--- | :--- |
| `react` / `react-dom` | `^19.2.8` | Component UI rendering, hooks, and context state management |
| `vite` / `@vitejs/plugin-react` | `^8.2.2` / `^6.1.0` | Development server (port `3000`) with Hot Module Replacement (HMR) and production bundler |
| `tailwindcss` / `@tailwindcss/vite` | `^4.3.3` | Utility-first styling, dark/light theme variables, responsive layout |
| `html5-qrcode` | `^2.3.8` | Real-time browser webcam / mobile camera 1D & 2D barcode scanning |
| `tesseract.js` | `^7.0.0` | Client-side WebAssembly OCR fallback capability |
| `jspdf` / `jspdf-autotable` | `^4.2.1` / `^5.0.8` | Client-side statutory PDF report generation (`src/utils/pdfGenerator.js`) |
| `lucide-react` | `^1.39.0` | Vector icon library across dashboards and navigation |

---

## 2. Frontend Folder Structure

```text
frontend/
├── index.html                           # HTML5 root template
├── package.json                         # Dependencies & npm scripts (dev, build, lint, preview)
├── vite.config.js                       # Vite port (3000) & /api proxy to FastAPI backend (8000)
├── vercel.json                          # Production API rewrite rules
└── src/
    ├── main.jsx                         # React DOM root mount
    ├── App.jsx                          # Master view router, state container & API handlers
    ├── index.css / App.css              # TailwindCSS v4 entry & custom styles
    ├── context/
    │   ├── AuthContext.jsx              # Authentication state & login/logout session handling
    │   └── ThemeContext.jsx             # Dark / Light mode theme state
    ├── data/
    │   └── restricted_substances_hazards.json  # Client-side hazard lookup copy
    ├── utils/
    │   └── pdfGenerator.js              # Exports scan analysis to downloadable PDF
    ├── components/
    │   ├── Navbar.jsx / Header.jsx / Sidebar.jsx  # App navigation shell
    │   ├── Chatbot.jsx                  # Context-aware AI assistant calling /api/chat
    │   ├── SettingsModal.jsx            # User preferences & threshold configuration
    │   ├── HelpModal.jsx                # Usage guide modal
    │   └── SplashAnimation.jsx          # Intro splash animation
    └── pages/
        ├── LandingPage.jsx              # Public landing overview
        ├── AuthPage.jsx                 # Login / Signup UI
        ├── Home.jsx                     # Main dashboard & quick actions
        ├── BarcodeScanner.jsx           # Live camera & manual barcode scanner
        ├── IngredientScanner.jsx        # Label photo upload, camera capture & manual text
        ├── ProductAnalysis.jsx          # 4-pillar safety report, scores, & regulatory badges
        ├── WorkflowAnalysis.jsx         # Step-by-step pipeline & workflow trace view
        ├── RegulatoryIntelligence.jsx   # Cross-country (IN, US, EU, DE, UK) additive explorer
        ├── ConsumerIntelligence.jsx     # Allergen & health profile (Diabetes/BP) evaluator
        ├── ModelExplorer.jsx            # ML model comparison & metrics view
        └── ScanHistory.jsx              # Past scan audit log viewer
```

---

## 3. How to Set Up & Run the Frontend

### Step 1: Install Dependencies
```powershell
cd C:\Users\lapto\Desktop\FINALYEARPROJECT\frontend
npm install
```

### Step 2: Run Development Server
```powershell
npm run dev
```
* **Dev URL:** `http://localhost:3000` (configured in `frontend/vite.config.js`).

### Step 3: Build for Production
```powershell
npm run build
```
* Outputs optimized static assets to `frontend/dist/`.

---

## 4. How the Frontend Works Internally

### A. Navigation & View Routing (`frontend/src/App.jsx`)
Instead of a heavy external router, `AppContent` in `src/App.jsx` manages two state layers:
1. **`currentView`** (`'landing' | 'auth' | 'app'`): Persisted in `sessionStorage` under `foodguard_current_view`.
2. **`activeTab`** (`'home' | 'barcode' | 'ingredient' | 'analysis' | 'history' | 'consumer'`, etc.): Controls which workspace page renders inside the authenticated app shell.
3. **`currentAnalysis`**: Stores the JSON safety report returned by the backend and immediately switches `activeTab` to `'analysis'` so `ProductAnalysis.jsx` displays the results.

### B. Client-Side Timeout & Error Protection
`safeFetchWithTimeout(url, options, timeoutMs = 25000)` wraps standard `fetch()` with an `AbortController`:
- Standard API calls (barcode/text) time out cleanly after **25 seconds**.
- Deep image OCR uploads (`/api/ocr/analyze`) allow **35 seconds** (`35000ms`).

---

## 5. How the Frontend Connects to the Backend

### A. Local Development Connection (`frontend/vite.config.js`)
In local development, the frontend never hardcodes `http://127.0.0.1:8000` in React components. Instead, all components make relative requests to `/api/...`, and Vite's dev proxy forwards them transparently to the FastAPI backend:

```javascript
// frontend/vite.config.js
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://127.0.0.1:8000',
      changeOrigin: true,
    }
  }
}
```
This eliminates CORS issues during local development.

### B. Production / Cloud Connection (`vercel.json`)
When deployed to Vercel, `vercel.json` rewrites every `/api/*` request directly to the hosted Render backend:
```json
{
  "rewrites": [
    {
      "source": "/api/:path*",
      "destination": "https://foodadulterationsystem.onrender.com/api/:path*"
    }
  ]
}
```

### C. Complete Frontend-to-Backend API Mapping
| Frontend Action / Component | HTTP Method & Endpoint | Payload / Params | Backend Handler |
| :--- | :--- | :--- | :--- |
| Barcode scan (`App.jsx` / `BarcodeScanner.jsx`) | `GET /api/barcode/{code}?country=IN` | Path: `code`, Query: `country` | `scan_barcode` |
| Manual / Text analysis (`App.jsx`) | `POST /api/analyze` | JSON: `{ product_name, ingredients, selected_country, category }` | `analyze_product_full` |
| Label Image / Camera OCR (`App.jsx` / `IngredientScanner.jsx`) | `POST /api/ocr/analyze` | `FormData` with `file` (image) | `process_ocr_and_analyze` |
| History list (`ScanHistory.jsx`) | `GET /api/history` | Query: `limit` | `get_history` |
| History record detail (`App.jsx`) | `GET /api/history/{record_id}` | Path: `record_id` | `get_history_detail` |
| AI Chatbot (`Chatbot.jsx`) | `POST /api/chat` | JSON: `{ message, active_tab, current_analysis }` | `chat_with_bot` |
| Regulatory comparison (`RegulatoryIntelligence.jsx`) | `GET /api/ingredients`, `GET /api/regulatory/compare/{id}` | Query / Path `ingredient_id` | `list_ingredients`, `compare_ingredient_regulatory` |
| Consumer suitability (`ConsumerIntelligence.jsx`) | `POST /api/consumer/evaluate` | JSON: `{ ingredients_text, user_preferences, nutrition }` | `evaluate_consumer` |
