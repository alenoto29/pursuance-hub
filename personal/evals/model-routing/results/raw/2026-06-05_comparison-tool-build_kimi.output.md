 ```html
<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Offerte Luce — Confronto Fornitori</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    
    :root{
      --white: #FFFFFF;
      --gray-50: #F9FAFB;
      --gray-100: #F3F4F6;
      --gray-200: #E5E7EB;
      --gray-300: #D1D5DB;
      --gray-400: #9CA3AF;
      --gray-500: #6B7280;
      --gray-600: #4B5563;
      --gray-700: #374151;
      --gray-800: #1F2937;
      --gray-900: #111827;
      --accent-blue: #2563EB;
      --accent-blue-hover: #1D4ED8;
      --accent-blue-light: #DBEAFE;
      --accent-teal: #0D9488;
      --accent-teal-light: #CCFBF1;
      --green-600: #059669;
      --green-500: #10B981;
      --green-100: #D1FAE5;
      --amber-500: #F59E0B;
      --amber-400: #FBBF24;
      --amber-100: #FEF3C7;
      --red-500: #EF4444;
      --red-100: #FEE2E2;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 14px;
      --shadow-sm: 0 1px 2px 0 rgba(0,0,0,0.05);
      --shadow: 0 1px 3px 0 rgba(0,0,0,0.08), 0 1px 2px -1px rgba(0,0,0,0.04);
      --shadow-lg: 0 8px 24px -4px rgba(0,0,0,0.08), 0 4px 8px -2px rgba(0,0,0,0.04);
      --shadow-xl: 0 20px 40px -8px rgba(0,0,0,0.12), 0 8px 16px -4px rgba(0,0,0,0.06);
    }

    html { font-size: 15px; -webkit-font-smoothing: antialiased; }
    
    body{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, 'Helvetica Neue', Arial, sans-serif;
      background: var(--gray-100);
      color: var(--gray-800);
      line-height: 1.55;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }

    /* HEADER */
    .header{
      background: var(--white);
      border-bottom: 1px solid var(--gray-200);
      position: sticky; top: 0; z-index: 50;
      box-shadow: var(--shadow-sm);
    }
    
    .header-inner{
      max-width: 1280px;
      margin: 0 auto;
      padding: 16px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }
    
    .brand{
      display: flex;
      align-items: center;
      gap: 12px;
      flex-shrink: 0;
    }
    
    .brand-badge{
      width: 40px; height: 40px;
      background: var(--accent-teal);
      border-radius: var(--radius-md);
      display: flex; align-items: center; justify-content: center;
      color: var(--white);
      font-weight: 800;
      font-size: 15px;
    }
    
    .brand-title{
      font-size: 20px;
      font-weight: 800;
      color: var(--gray-900);
      letter-spacing: -0.4px;
      line-height: 1.2;
    }
    
    .brand-sub{
      font-size: 12px;
      color: var(--gray-400);
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.6px;
    }
    
    .header-meta{
      text-align: right;
      font-size: 12px;
      color: var(--gray-500);
      line-height: 1.5;
    }
    
    .header-meta strong{
      color: var(--gray-700);
      font-weight: 600;
    }
    
    @media (max-width: 640px){
      .header-inner{ padding: 14px 16px; flex-wrap: wrap; }
      .brand-title{ font-size: 17px; }
      .header-meta{ display: none; }
    }

    /* LAYOUT */
    .main{
      max-width: 1280px;
      margin: 0 auto;
      padding: 24px 24px 80px;
      display: grid;
      grid-template-columns: 260px 1fr;
      gap: 28px;
      align-items: start;
      width: 100%;
      flex: 1;
    }
    
    @media (max-width: 1024px){
      .main{ grid-template-columns: 1fr; gap: 20px; padding: 20px 16px 80px; }
    }
    
    @media (max-width: 640px){
      .main{ padding: 16px 12px 80px; }
    }

    /* SIDEBAR FILTERS */
    .sidebar{ position: sticky; top: 88px; }
    
    .filter-panel{
      background: var(--white);
      border: 1px solid var(--gray-200);
      border-radius: var(--radius-lg);
      overflow: hidden;
      box-shadow: var(--shadow);
    }
    
    .filter-head{
      padding: 18px 20px 14px;
      border-bottom: 1px solid var(--gray-100);
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    
    .filter-title{
      font-size: 14px;
      font-weight: 700;
      color: var(--gray-900);
      letter-spacing: -0.2px;
    }
    
    .filter-count{
      font-size: 11px;
      font-weight: 700;
      color: var(--accent-teal);
      background: var(--accent-teal-light);
      padding: 2px 8px;
      border-radius: 20px;
    }
    
    .filter-body{ padding: 10px 0; }
    
    .filter-group{ padding: 14px 20px; border-bottom: 1px solid var(--gray-100); }
    
    .filter-group:last-child{ border-bottom: none; }
    
    .filter-label{
      font-size: 11px;
      font-weight: 700;
      color: var(--gray-400);
      text-transform: uppercase;
      letter-spacing: 0.7px;
      margin-bottom: 10px;
      display: block;
    }
    
    .filter-options{ display: flex; flex-direction: column; gap: 5px; }
    
    .filter-btn{
      display: flex;
      align-items: center;
      gap: 10px;
      width: 100%;
      padding: 9px 11px;
      border: 1.5px solid transparent;
      border-radius: var(--radius-md);
      background: transparent;
      color: var(--gray-600);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.14s ease;
      font-family: inherit;
      text-align: left;
    }
    
    .filter-btn:hover{ background: var(--gray-50); color: var(--gray-800); }
    
    .filter-btn.active{
      background: var(--accent-teal-light);
      color: var(--accent-teal);
      border-color: var(--accent-teal);
      font-weight: 700;
    }
    
    .filter-btn.active .filter-dot{ background: var(--accent-teal); }
    
    .filter-dot{
      width: 8px; height: 8px;
      border-radius: 50%;
      background: var(--gray-300);
      flex-shrink: 0;
      transition: background 0.14s ease;
    }
    
    .filter-toggle-switch{
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
      padding: 9px 11px;
      border: 1.5px solid transparent;
      border-radius: var(--radius-md);
      background: transparent;
      color: var(--gray-600);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.14s ease;
      font-family: inherit;
    }
    
    .filter-toggle-switch:hover{ background: var(--gray-50); color: var(--gray-800); }
    
    .filter-toggle-switch.active{
      background: var(--accent-blue-light);
      color: var(--accent-blue);
      border-color: var(--accent-blue);
      font-weight: 700;
    }
    
    .toggle-pill{
      width: 40px; height: 22px;
      background: var(--gray-200);
      border-radius: 11px;
      position: relative;
      flex-shrink: 0;
      transition: background 0.18s ease;
    }
    
    .toggle-pill::after{
      content: '';
      position: absolute;
      top: 2px; left: 2px;
      width: 18px; height: 18px;
      background: var(--white);
      border-radius: 50%;
      box-shadow: var(--shadow);
      transition: transform 0.18s ease;
    }
    
    .active .toggle-pill{ background: var(--accent-blue); }
    
    .active .toggle-pill::after{ transform: translateX(18px); }
    
    .partner-badge-inline{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--green-100);
      color: var(--green-600);
      font-size: 10px;
      font-weight: 700;
      padding: 1px 6px 1px 5px;
      border-radius: 12px;
      line-height: 1.4;
    }
    
    .partner-heart{
      width: 10px; height: 10px;
      fill: var(--green-500);
      display: inline-block;
    }

    /* TOOLBAR */
    .toolbar{
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 18px;
      flex-wrap: wrap;
    }
    
    .result-count{
      font-size: 13px;
      font-weight: 500;
      color: var(--gray-500);
      flex-shrink: 0;
    }
    
    .result-count strong{
      color: var(--gray-800);
      font-weight: 700;
    }
    
    .sort-bar{
      display: flex;
      align-items: center;
      gap: 6px;
      margin-left: auto;
      flex-wrap: wrap;
    }
    
    .sort-label{
      font-size: 11px;
      font-weight: 700;
      color: var(--gray-400);
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    
    .sort-btn{
      padding: 7px 14px;
      border: 1px solid var(--gray-200);
      border-radius: var(--radius-sm);
      background: var(--white);
      color: var(--gray-600);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.14s ease;
      font-family: inherit;
      white-space: nowrap;
    }
    
    .sort-btn:hover{ border-color: var(--gray-300); background: var(--gray-50); }
    
    .sort-btn.active{
      background: var(--accent-teal);
      color: var(--white);
      border-color: var(--accent-teal);
      font-weight: 700;
    }
    
    @media (max-width: 640px){
      .sort-bar{ width: 100%; margin-left: 0; }
      .sort-label{ display: none; }
      .sort-btn{ flex: 1; font-size: 12px; padding: 7px 10px; text-align: center; }
    }

    /* GRID */
    .offer-grid{
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    /* OFFER ROW CARD */
    .offer-row{
      background: var(--white);
      border: 1.5px solid var(--gray-200);
      border-radius: var(--radius-lg);
      transition: all 0.18s ease;
      position: relative;
      overflow: hidden;
    }
    
    .offer-row:hover{
      border-color: var(--gray-300);
      box-shadow: var(--shadow-lg);
      transform: translateY(-1px);
    }
    
    .offer-row.in-comparison{
      border-color: var(--accent-blue);
      box-shadow: 0 0 0 3px var(--accent-blue-light);
    }
    
    .offer-row-inner{
      padding: 18px 20px;
      display: grid;
      grid-template-columns