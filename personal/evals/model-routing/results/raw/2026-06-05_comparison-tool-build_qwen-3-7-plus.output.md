8
```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Offerte Luce - Mercato Libero</title>
    <style>
        :root {
            --color-bg: #f8fafc;
            --color-surface: #ffffff;
            --color-primary: #1e3a8a;
            --color-primary-light: #3b82f6;
            --color-accent: #059669;
            --color-accent-light: #d1fae5;
            --color-text: #0f172a;
            --color-text-muted: #64748b;
            --color-border: #e2e8f0;
            --color-warning: #f59e0b;
            --color-danger: #ef4444;
            --radius-sm: 6px;
            --radius-md: 12px;
            --radius-lg: 16px;
            --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
            --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
            --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: var(--font-sans);
            background-color: var(--color-bg);
            color: var(--color-text);
            line-height: 1.5;
            -webkit-font-smoothing: antialiased;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 24px 16px;
        }

        /* Header */
        .header {
            margin-bottom: 32px;
            padding-bottom: 24px;
            border-bottom: 1px solid var(--color-border);
        }

        .header h1 {
            font-size: 1.75rem;
            font-weight: 700;
            color: var(--color-primary);
            margin-bottom: 8px;
            letter-spacing: -0.025em;
        }

        .header-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 16px;
            font-size: 0.875rem;
            color: var(--color-text-muted);
        }

        .meta-tag {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: var(--color-surface);
            padding: 6px 12px;
            border-radius: 20px;
            border: 1px solid var(--color-border);
            font-weight: 500;
        }

        .meta-tag strong {
            color: var(--color-text);
        }

        /* Controls */
        .controls {
            background: var(--color-surface);
            padding: 20px;
            border-radius: var(--radius-lg);
            box-shadow: var(--shadow-sm);
            border: 1px solid var(--color-border);
            margin-bottom: 24px;
            display: flex;
            flex-wrap: wrap;
            gap: 24px;
            align-items: center;
            justify-content: space-between;
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .control-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
            color: var(--color-text-muted);
        }

        .filter-chips {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }

        .chip {
            padding: 8px 16px;
            border-radius: 20px;
            border: 1px solid var(--color-border);
            background: var(--color-bg);
            color: var(--color-text-muted);
            font-size: 0.875rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s ease;
            user-select: none;
        }

        .chip:hover {
            border-color: var(--color-primary-light);
            color: var(--color-primary);
        }

        .chip.active {
            background: var(--color-primary);
            color: white;
            border-color: var(--color-primary);
        }

        .sort-select {
            padding: 10px 36px 10px 16px;
            border-radius: var(--radius-sm);
            border: 1px solid var(--color-border);
            background-color: var(--color-bg);
            color: var(--color-text);
            font-size: 0.875rem;
            font-weight: 500;
            cursor: pointer;
            appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%2364748b'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 12px center;
            background-size: 16px;
            transition: border-color 0.2s;
        }

        .sort-select:focus {
            outline: none;
            border-color: var(--color-primary-light);
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }

        /* Offer List */
        .offer-list {
            display: flex;
            flex-direction: column;
            gap: 16px;
        }

        .offer-card {
            display: grid;
            grid-template-columns: 1.8fr 1.2fr 1.2fr 1fr 1fr;
            gap: 20px;
            align-items: center;
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-md);
            padding: 24px;
            transition: all 0.2s ease;
            position: relative;
        }

        .offer-card:hover {
            box-shadow: var(--shadow-md);
            border-color: var(--color-primary-light);
            transform: translateY(-2px);
        }

        .offer-card.selected {
            border-color: var(--color-primary);
            background-color: #eff6ff;
            box-shadow: var(--shadow-md), 0 0 0 1px var(--color-primary);
        }

        /* Grid Areas */
        .area-brand {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .brand-name {
            font-size: 1.125rem;
            font-weight: 700;
            color: var(--color-text);
        }

        .offer-name {
            font-size: 0.875rem;
            color: var(--color-text-muted);
            font-weight: 500;
        }

        .badge-row {
            display: flex;
            gap: 8px;
            margin-top: 8px;
            flex-wrap: wrap;
        }

        .badge {
            font-size: 0.75rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 4px;
            text-transform: uppercase;
            letter-spacing: 0.025em;
        }

        .badge-fisso {
            background: #dbeafe;
            color: #1e40af;
        }

        .badge-variabile {
            background: #fef3c7;
            color: #92400e;
        }

        .badge-partner {
            background: var(--color-accent-light);
            color: var(--color-accent);
            display: inline-flex;
            align-items: center;
            gap: 4px;
        }

        .badge-partner::before {
            content: "✓";
            font-weight: 800;
        }

        .area-pricing {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .price-main {
            font-size: 1.5rem;
            font-weight: 800;
            color: var(--color-primary);
            line-height: 1;
        }

        .price-unit {
            font-size: 0.875rem;
            font-weight: 500;
            color: var(--color-text-muted);
        }

        .price-detail {
            font-size: 0.75rem;
            color: var(--color-text-muted);
            margin-top: 4px;
        }

        .area-reviews {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .rating-row {
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .stars {
            color: #fbbf24;
            font-size: 1rem;
            letter-spacing: -1px;
        }

        .rating-number {
            font-weight: 700;
            color: var(--color-text);
        }

        .review-count {
            font-size: 0.875rem;
            color: var(--color-text-muted);
        }

        .area-score {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 4px;
        }

        .score-circle {
            width: 56px;
            height: 56px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            font-weight: 800;
            color: white;
            box-shadow: var(--shadow-sm);
        }

        .score-label {
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--color-text-muted);
            text-align: center;
        }

        .area-actions {
            display: flex;
            justify-content: flex-end;
            align-items: center;
        }

        .checkbox-wrapper {
            display: flex;
            align-items: center;
            gap: 8px;
            cursor: pointer;
            padding: 8px 12px;
            border-radius: var(--radius-sm);
            transition: background 0.2s;
        }

        .checkbox-wrapper:hover {
            background: rgba(30, 58, 138, 0.05);
        }

        .checkbox-wrapper input[type="checkbox"] {
            width: 20px;
            height: 20px;
            accent-color: var(--color-primary);
            cursor: pointer;
        }

        .checkbox-label {
            font-size: 0.875rem;
            font-weight: 600;
            color: var(--color-text);
        }

        /* Empty State */
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: var(--color-text-muted);
        }

        .empty-state svg {
            width: 48px;
            height: 48px;
            margin-bottom: 16px;
            color: var(--color-border);
        }

        /* Compare Bar */
        .compare-bar {
            position: fixed;
            bottom: 24px;
            left: 50%;
            transform: translateX(-50%) translateY(100px);
            background: var(--color-primary);
            color: white;
            padding: 16px 32px;
            border-radius: 50px;
            box-shadow: var(--shadow-lg);
            display: flex;
            align-items: center;
            gap: 24px;
            z-index: 100;
            transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .compare-bar.visible {
            transform: translateX(-50%) translateY(0);
        }

        .compare-count {
            font-weight: 700;
            font-size: 1rem;
        }

        .compare-btn {
            background: white;
            color: var(--color-primary);
            border: none;
            padding: 10px 24px;
            border-radius: 24px;
            font-weight: 700;
            font-size: 0.875rem;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .compare-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }

        .compare-clear {
            background: transparent;
            border: 1px solid rgba(255,255,255,0.3);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.875rem;
            cursor: pointer;
            transition: background 0.2s;
        }

        .compare-clear:hover {
            background: rgba(255,255,255,0.1);
        }

        /* Modal */
        .modal-overlay {
            position: fixed;
            inset: 0;
            background: rgba(15, 23, 42, 0.6);
            backdrop-filter: blur(4px);
            z-index: 200;
            display: none;
            align-items: center;
            justify-content: center;
            padding: 24px;
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .modal-overlay.active {
            display: flex;
            opacity: 1;
        }

        .modal-content {
            background: var(--color-surface);
            border-radius: var(--radius-lg);
            width: 100%;
            max-width: 1000px;
            max-height: 90vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            box-shadow: var(--shadow-lg);
            transform: scale(0.95);
            transition: transform 0.3s ease;
        }

        .modal-overlay.active .modal-content {
            transform: scale(1);
        }

        .modal-header {
            padding: 24px;
            border-bottom: 1px solid var(--color-border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .modal-title {
            font-size: 1.25rem;
            font-weight: 700;
            color: var(--color-primary);
        }

        .modal-close {
            background: none;
            border: none;
            font-size: 1.5rem;
            color: var(--color-text-muted);
            cursor: pointer;
            width: 36px;
            height: 36px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 50%;
            transition: background 0.2s;
        }

        .modal-close:hover {
            background: var(--color-bg);
           