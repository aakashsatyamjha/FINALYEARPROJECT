import React, { useState, useEffect } from 'react';
import {
  Barcode,
  FileText,
  ArrowRight,
  Globe,
  Tag,
  UserCheck,
  Sparkles,
  Upload,
  Loader2,
  Camera
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const DEFAULT_RECENT_SCANS = [
  {
    barcode: "8901058921090",
    name: "Parle Coloured Candy (INS 127 Erythrosine)",
    brand: "Parle",
    date: "29/10/2026",
    risk: "High (US FDA Revoked, India OK)",
    riskBadge: "bg-red-50 text-red-700 border-red-200"
  },
  {
    barcode: "7622210817014",
    name: "Oreo Original Cookies (INS 171 Titanium Dioxide)",
    brand: "Mondelez",
    date: "29/10/2026",
    risk: "Alert (EU EFSA Banned, India/USA OK)",
    riskBadge: "bg-red-50 text-red-700 border-red-200"
  },
  {
    barcode: "8906127550010",
    name: "Natural Peanut Butter Crunch",
    brand: "Alpino",
    date: "29/10/2026",
    risk: "Low (All Countries OK)",
    riskBadge: "bg-green-50 text-green-700 border-green-200"
  },
  {
    barcode: "8901262010047",
    name: "Amul Pure Cow Ghee 1L",
    brand: "Amul",
    date: "28/10/2026",
    risk: "Low (All Countries OK)",
    riskBadge: "bg-green-50 text-green-700 border-green-200"
  }
];

const COUNTRY_OPTIONS = [
  { code: 'IN', label: 'India (FSSAI)' },
  { code: 'EU', label: 'European Union (EFSA)' },
  { code: 'US', label: 'USA (FDA)' },
  { code: 'DE', label: 'Germany (BVL)' },
  { code: 'UK', label: 'United Kingdom (FSA)' }
];

const CATEGORY_OPTIONS = [
  'Packaged Food',
  'Snacks & Chips',
  'Biscuits & Bakery',
  'Beverages',
  'Dairy & Sweets',
  'Confectionery'
];

const QUICK_SAMPLES = [
  {
    label: 'Candy (INS 127)',
    name: 'Coloured Fruit Candy',
    ingredients: 'Sugar, Liquid Glucose, Citric Acid, Erythrosine (INS 127), Artificial Flavour'
  },
  {
    label: 'Cookies (INS 171)',
    name: 'Chocolate Sandwich Cookies',
    ingredients: 'Wheat flour, Sugar, Palm oil, Cocoa solids, Titanium Dioxide (INS 171), Sodium Benzoate (INS 211)'
  },
  {
    label: 'Clean Peanut Butter',
    name: 'Natural Peanut Butter',
    ingredients: 'Roasted Peanuts (100%)'
  }
];

const PREFERENCE_LABELS = {
  vegetarian: 'Vegetarian',
  vegan: 'Vegan',
  low_sugar: 'Low Sugar',
  low_sodium: 'Low Sodium',
  gluten_free: 'Gluten-Free',
  allergen_safe: 'Allergen Alert',
  low_additives: 'Low Additives'
};

export default function Home({
  setActiveTab,
  onSelectSample,
  onAnalyzeIngredients,
  onAnalyzeImage,
  loading = false
}) {
  const { user } = useAuth();
  const [historyRecords, setHistoryRecords] = useState([]);

  // Context state
  const [selectedCountry, setSelectedCountry] = useState('IN');
  const [category, setCategory] = useState('Packaged Food');
  const [userPreferences, setUserPreferences] = useState(() => {
    try {
      const saved = localStorage.getItem('foodguard_user_preferences');
      return saved ? JSON.parse(saved) : { vegetarian: true, low_sugar: true, allergen_safe: true, low_additives: true };
    } catch {
      return { vegetarian: true, low_sugar: true, allergen_safe: true, low_additives: true };
    }
  });

  // Input state
  const [inputMode, setInputMode] = useState('ingredients'); // 'ingredients' | 'barcode' | 'image'
  const [productName, setProductName] = useState('');
  const [ingredientsText, setIngredientsText] = useState('');
  const [barcodeInput, setBarcodeInput] = useState('');
  const [selectedFile, setSelectedFile] = useState(null);

  useEffect(() => {
    fetchRecentScans();
  }, []);

  const fetchRecentScans = async () => {
    try {
      const res = await fetch('/api/history?limit=5');
      if (res.ok) {
        const data = await res.json();
        if (data && data.length > 0) {
          const formatted = data.map(item => {
            let risk = item.risk_level || 'Low';
            if (risk.toLowerCase().includes('high') || risk.toLowerCase().includes('banned')) risk = 'High';
            else if (risk.toLowerCase().includes('mod') || risk.toLowerCase().includes('cond')) risk = 'Medium';
            else risk = 'Low';

            let badge = "bg-green-50 text-green-700 border-green-200";
            if (risk === 'High') badge = "bg-red-50 text-red-700 border-red-200";
            if (risk === 'Medium') badge = "bg-amber-50 text-amber-700 border-amber-200";

            return {
              barcode: item.barcode || item.id,
              name: item.product_name || 'Packaged Product',
              brand: item.brand || 'Brand',
              date: item.created_at ? new Date(item.created_at).toLocaleDateString() : 'Recent',
              risk,
              riskBadge: badge
            };
          });
          setHistoryRecords(formatted);
          return;
        }
      }
    } catch (e) {
      console.log("Recent scans fetch:", e);
    }
    setHistoryRecords(DEFAULT_RECENT_SCANS);
  };

  const togglePreference = (key) => {
    const updated = { ...userPreferences, [key]: !userPreferences[key] };
    setUserPreferences(updated);
    try {
      localStorage.setItem('foodguard_user_preferences', JSON.stringify(updated));
    } catch (_) {}
  };

  const activePrefLabels = Object.entries(userPreferences || {})
    .filter(([, enabled]) => Boolean(enabled))
    .map(([key]) => PREFERENCE_LABELS[key] || key);

  const selectedCountryLabel = COUNTRY_OPTIONS.find(c => c.code === selectedCountry)?.label || selectedCountry;

  const handleSubmitWithContext = (e) => {
    e.preventDefault();
    if (loading) return;

    if (inputMode === 'ingredients') {
      if (!ingredientsText.trim() || !onAnalyzeIngredients) return;
      onAnalyzeIngredients(
        ingredientsText.trim(),
        productName.trim() || 'Custom Food Product',
        selectedCountry,
        category,
        userPreferences
      );
    } else if (inputMode === 'barcode') {
      if (!barcodeInput.trim() || !onSelectSample) return;
      onSelectSample(barcodeInput.trim(), selectedCountry);
    } else if (inputMode === 'image') {
      if (!selectedFile || !onAnalyzeImage) return;
      onAnalyzeImage(selectedFile);
    }
  };

  const recordsToDisplay = historyRecords.length > 0 ? historyRecords : DEFAULT_RECENT_SCANS;

  return (
    <div className="max-w-4xl mx-auto space-y-6">

      {/* ── Welcome Header ── */}
      <div className="space-y-1 border-b border-gray-200 pb-4">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.name || 'Aakash'}
        </h1>
        <p className="text-sm text-gray-600">
          Set your analysis context and enter a product, barcode, or label image below.
        </p>
      </div>

      {/* ── Context + Input Workspace ── */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-xs overflow-hidden">

        {/* 1. Context Configuration Header */}
        <div className="bg-blue-50/70 border-b border-blue-100 p-4 space-y-3">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <div className="flex items-center gap-2 text-xs font-bold text-blue-900 uppercase tracking-wide">
              <Sparkles className="w-4 h-4 text-blue-600" />
              <span>Step 1: Analysis Context</span>
            </div>
            <button
              type="button"
              onClick={() => setActiveTab('consumer')}
              className="text-xs text-blue-700 hover:underline font-medium flex items-center gap-1 cursor-pointer"
            >
              <UserCheck className="w-3.5 h-3.5" />
              <span>Edit Full Profile</span>
            </button>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {/* Country Context */}
            <label className="block space-y-1">
              <span className="text-xs font-semibold text-gray-700 flex items-center gap-1.5">
                <Globe className="w-3.5 h-3.5 text-blue-600" />
                Regulatory Region
              </span>
              <select
                value={selectedCountry}
                onChange={(e) => setSelectedCountry(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-gray-300 rounded text-xs font-medium text-gray-900 focus:outline-none focus:border-blue-600"
              >
                {COUNTRY_OPTIONS.map((c) => (
                  <option key={c.code} value={c.code}>{c.label}</option>
                ))}
              </select>
            </label>

            {/* Category Context */}
            <label className="block space-y-1">
              <span className="text-xs font-semibold text-gray-700 flex items-center gap-1.5">
                <Tag className="w-3.5 h-3.5 text-blue-600" />
                Product Category
              </span>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full px-3 py-2 bg-white border border-gray-300 rounded text-xs font-medium text-gray-900 focus:outline-none focus:border-blue-600"
              >
                {CATEGORY_OPTIONS.map((cat) => (
                  <option key={cat} value={cat}>{cat}</option>
                ))}
              </select>
            </label>
          </div>

          {/* Dietary Context Toggles */}
          <div className="space-y-1.5">
            <span className="text-[11px] font-semibold text-gray-600 block">
              Active Dietary Context (click to toggle):
            </span>
            <div className="flex flex-wrap gap-1.5">
              {Object.entries(PREFERENCE_LABELS).map(([key, label]) => {
                const active = Boolean(userPreferences?.[key]);
                return (
                  <button
                    key={key}
                    type="button"
                    onClick={() => togglePreference(key)}
                    className={`px-2.5 py-1 rounded-full text-[11px] font-medium border transition-colors cursor-pointer ${
                      active
                        ? 'bg-blue-600 text-white border-blue-600'
                        : 'bg-white text-gray-600 border-gray-300 hover:border-blue-400'
                    }`}
                  >
                    {active ? `✓ ${label}` : label}
                  </button>
                );
              })}
            </div>
          </div>
        </div>

        {/* 2. Input with Context Form */}
        <form onSubmit={handleSubmitWithContext} className="p-5 space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <span className="text-xs font-bold text-gray-800 uppercase tracking-wide">
              Step 2: Input with Context
            </span>

            {/* Input Mode Tabs */}
            <div className="inline-flex rounded-md border border-gray-200 bg-gray-50 p-0.5 text-xs">
              <button
                type="button"
                onClick={() => setInputMode('ingredients')}
                className={`px-3 py-1 rounded font-medium cursor-pointer transition-colors ${
                  inputMode === 'ingredients' ? 'bg-white text-blue-600 shadow-xs' : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Ingredients
              </button>
              <button
                type="button"
                onClick={() => setInputMode('barcode')}
                className={`px-3 py-1 rounded font-medium cursor-pointer transition-colors ${
                  inputMode === 'barcode' ? 'bg-white text-blue-600 shadow-xs' : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Barcode
              </button>
              <button
                type="button"
                onClick={() => setInputMode('image')}
                className={`px-3 py-1 rounded font-medium cursor-pointer transition-colors ${
                  inputMode === 'image' ? 'bg-white text-blue-600 shadow-xs' : 'text-gray-600 hover:text-gray-900'
                }`}
              >
                Label Image
              </button>
            </div>
          </div>

          {inputMode === 'ingredients' && (
            <div className="space-y-3">
              <input
                type="text"
                value={productName}
                onChange={(e) => setProductName(e.target.value)}
                placeholder="Product name (e.g. Parle Candy, Masala Noodles)"
                className="w-full px-3 py-2 border border-gray-300 rounded text-xs focus:outline-none focus:border-blue-600"
              />
              <textarea
                rows={3}
                value={ingredientsText}
                onChange={(e) => setIngredientsText(e.target.value)}
                placeholder="Paste or type ingredient list (e.g. Sugar, Palm oil, Erythrosine INS 127, Sodium Benzoate)..."
                className="w-full px-3 py-2 border border-gray-300 rounded text-xs focus:outline-none focus:border-blue-600"
              />
              <div className="flex flex-wrap items-center gap-1.5 text-[11px] text-gray-500">
                <span>Quick fill:</span>
                {QUICK_SAMPLES.map((sample) => (
                  <button
                    key={sample.label}
                    type="button"
                    onClick={() => {
                      setProductName(sample.name);
                      setIngredientsText(sample.ingredients);
                    }}
                    className="px-2 py-0.5 rounded bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium cursor-pointer"
                  >
                    {sample.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {inputMode === 'barcode' && (
            <div className="space-y-3">
              <div className="flex gap-2">
                <input
                  type="text"
                  value={barcodeInput}
                  onChange={(e) => setBarcodeInput(e.target.value)}
                  placeholder="Enter product barcode (e.g. 8901058921090)"
                  className="flex-1 px-3 py-2 border border-gray-300 rounded text-xs font-mono focus:outline-none focus:border-blue-600"
                />
                <button
                  type="button"
                  onClick={() => setActiveTab('barcode')}
                  className="px-3 py-2 rounded border border-gray-300 hover:bg-gray-50 text-xs font-medium text-gray-700 flex items-center gap-1.5 cursor-pointer"
                >
                  <Camera className="w-3.5 h-3.5" />
                  <span>Use Camera</span>
                </button>
              </div>
            </div>
          )}

          {inputMode === 'image' && (
            <div className="space-y-3">
              <label className="flex flex-col items-center justify-center border-2 border-dashed border-gray-300 hover:border-blue-400 rounded-lg p-5 cursor-pointer bg-gray-50/50 transition-colors">
                <Upload className="w-5 h-5 text-blue-600 mb-1.5" />
                <span className="text-xs font-medium text-gray-800">
                  {selectedFile ? selectedFile.name : 'Click to select an ingredient label image'}
                </span>
                <span className="text-[11px] text-gray-500 mt-0.5">
                  PNG, JPG, or WEBP for OCR extraction
                </span>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
                  className="hidden"
                />
              </label>
            </div>
          )}

          {/* Context Summary + Submit */}
          <div className="pt-2 border-t border-gray-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <p className="text-[11px] text-gray-600">
              <span className="font-semibold text-gray-800">Context attached:</span>{' '}
              {selectedCountryLabel} • {category}
              {activePrefLabels.length > 0 ? ` • ${activePrefLabels.join(', ')}` : ''}
            </p>
            <button
              type="submit"
              disabled={
                loading ||
                (inputMode === 'ingredients' && !ingredientsText.trim()) ||
                (inputMode === 'barcode' && !barcodeInput.trim()) ||
                (inputMode === 'image' && !selectedFile)
              }
              className="px-4 py-2 rounded bg-blue-600 hover:bg-blue-700 disabled:opacity-50 text-white text-xs font-semibold flex items-center justify-center gap-2 cursor-pointer transition-colors"
            >
              {loading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>Analyzing with Context...</span>
                </>
              ) : (
                <>
                  <span>Analyze with Context</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {/* ── Secondary Quick Links to Full Scanners ── */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <button
          onClick={() => setActiveTab('barcode')}
          className="p-3.5 rounded-lg bg-white border border-gray-200 hover:border-blue-500 text-left flex items-center justify-between group cursor-pointer transition-colors"
        >
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-blue-50 text-blue-600 flex items-center justify-center">
              <Barcode className="w-4 h-4" />
            </div>
            <div>
              <h2 className="font-semibold text-gray-900 text-xs group-hover:text-blue-600">
                Full Barcode & Camera Scanner
              </h2>
              <p className="text-[11px] text-gray-500">Live webcam barcode scanning</p>
            </div>
          </div>
          <ArrowRight className="w-3.5 h-3.5 text-gray-400 group-hover:text-blue-600" />
        </button>

        <button
          onClick={() => setActiveTab('ingredient')}
          className="p-3.5 rounded-lg bg-white border border-gray-200 hover:border-blue-500 text-left flex items-center justify-between group cursor-pointer transition-colors"
        >
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded bg-green-50 text-green-600 flex items-center justify-center">
              <FileText className="w-4 h-4" />
            </div>
            <div>
              <h2 className="font-semibold text-gray-900 text-xs group-hover:text-blue-600">
                Full OCR Label Scanner
              </h2>
              <p className="text-[11px] text-gray-500">Camera capture & image preview</p>
            </div>
          </div>
          <ArrowRight className="w-3.5 h-3.5 text-gray-400 group-hover:text-blue-600" />
        </button>
      </div>

      {/* ── Recent Assessments Table ── */}
      <div className="bg-white rounded-lg border border-gray-200 p-5 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-gray-900">
            Recent Assessments
          </h2>
          <button
            onClick={() => setActiveTab('history')}
            className="text-xs text-blue-600 hover:underline font-medium"
          >
            View All History →
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-gray-200 text-gray-500 font-semibold bg-gray-50">
                <th className="py-2.5 px-3">Product</th>
                <th className="py-2.5 px-3">Risk Level</th>
                <th className="py-2.5 px-3">Date</th>
                <th className="py-2.5 px-3 text-right">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {recordsToDisplay.map((rec, i) => (
                <tr key={i} className="hover:bg-gray-50 transition-colors">
                  <td className="py-3 px-3">
                    <span className="font-semibold text-gray-900 block">{rec.name}</span>
                    <span className="text-[11px] text-gray-500 font-mono">{rec.barcode}</span>
                  </td>
                  <td className="py-3 px-3">
                    <span className={`inline-block px-2 py-0.5 rounded text-[11px] font-bold border ${rec.riskBadge}`}>
                      {rec.risk}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-gray-600">
                    {rec.date}
                  </td>
                  <td className="py-3 px-3 text-right">
                    <button
                      onClick={() => onSelectSample(rec.barcode, selectedCountry)}
                      className="px-2.5 py-1 rounded bg-gray-100 hover:bg-gray-200 text-gray-700 font-medium text-xs transition-colors cursor-pointer"
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

    </div>
  );
}
