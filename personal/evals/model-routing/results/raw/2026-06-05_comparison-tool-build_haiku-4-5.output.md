```html
<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Offerte Energia - Papernest</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            min-height: 100vh;
            padding: 20px;
            color: #2c3e50;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        header {
            text-align: center;
            margin-bottom: 40px;
            padding: 30px 20px;
        }

        header h1 {
            font-size: 2.5em;
            font-weight: 700;
            color: #1a252f;
            margin-bottom: 8px;
            letter-spacing: -0.5px;
        }

        header p {
            font-size: 1.1em;
            color: #546e7a;
            font-weight: 400;
        }

        .controls {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 8px;
        }

        .control-group label {
            font-size: 0.95em;
            font-weight: 600;
            color: #1a252f;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .control-group select,
        .control-group input {
            padding: 12px 14px;
            border: 2px solid #e0e6ed;
            border-radius: 8px;
            font-size: 0.95em;
            font-family: inherit;
            transition: all 0.2s ease;
            background: white;
            color: #2c3e50;
        }

        .control-group select:hover,
        .control-group input:hover {
            border-color: #b0bec5;
        }

        .control-group select:focus,
        .control-group input:focus {
            outline: none;
            border-color: #0066cc;
            box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1);
        }

        .compare-controls {
            display: flex;
            gap: 12px;
            align-items: flex-end;
        }

        .compare-controls button {
            padding: 12px 20px;
            background: #0066cc;
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 0.95em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            white-space: nowrap;
        }

        .compare-controls button:hover {
            background: #0052a3;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0, 102, 204, 0.25);
        }

        .compare-controls button:active {
            transform: translateY(0);
        }

        .results-info {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding: 0 5px;
        }

        .results-count {
            font-size: 0.95em;
            color: #546e7a;
            font-weight: 500;
        }

        .view-toggle {
            display: flex;
            gap: 10px;
        }

        .view-toggle button {
            padding: 8px 14px;
            border: 2px solid #e0e6ed;
            background: white;
            color: #546e7a;
            border-radius: 6px;
            font-size: 0.9em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .view-toggle button.active {
            background: #0066cc;
            color: white;
            border-color: #0066cc;
        }

        .offers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }

        .offer-card {
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
            transition: all 0.3s ease;
            cursor: pointer;
            position: relative;
            display: flex;
            flex-direction: column;
        }

        .offer-card:hover {
            transform: translateY(-6px);
            box-shadow: 0 12px 24px rgba(0, 0, 0, 0.12);
        }

        .offer-card.selected {
            border: 3px solid #0066cc;
            box-shadow: 0 0 0 1px rgba(0, 102, 204, 0.15), 0 12px 24px rgba(0, 102, 204, 0.15);
        }

        .card-header {
            padding: 20px;
            border-bottom: 2px solid #f5f7fa;
            background: linear-gradient(135deg, #fafbfc 0%, #f5f7fa 100%);
        }

        .fornitore-name {
            font-size: 0.85em;
            color: #7f8c8d;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 600;
            margin-bottom: 6px;
        }

        .offer-name {
            font-size: 1.15em;
            font-weight: 700;
            color: #1a252f;
            margin-bottom: 8px;
            line-height: 1.3;
        }

        .offer-badges {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
        }

        .badge {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 5px;
            font-size: 0.8em;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.3px;
        }

        .badge.tipo-fisso {
            background: #e8f4f8;
            color: #00838f;
        }

        .badge.tipo-variabile {
            background: #fff3e0;
            color: #e65100;
        }

        .badge.partner {
            background: #f3e5f5;
            color: #6a1b9a;
        }

        .card-body {
            padding: 20px;
            flex-grow: 1;
            display: flex;
            flex-direction: column;
            gap: 18px;
        }

        .price-section {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            padding-bottom: 16px;
            border-bottom: 1px solid #f0f2f5;
        }

        .price-block {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }

        .price-label {
            font-size: 0.8em;
            color: #7f8c8d;
            text-transform: uppercase;
            letter-spacing: 0.3px;
            font-weight: 600;
        }

        .price-value {
            font-size: 1.5em;
            font-weight: 700;
            color: #0066cc;
        }

        .price-value.stima {
            font-size: 1.3em;
        }

        .kwh-rate {
            font-size: 0.85em;
            color: #546e7a;
            margin-top: 2px;
        }

        .reviews-section {
            display: flex;
            align-items: center;
            gap: 12px;
            padding-bottom: 16px;
            border-bottom: 1px solid #f0f2f5;
        }

        .rating-badge {
            display: flex;
            align-items: center;
            justify-content: center;
            width: 50px;
            height: 50px;
            background: linear-gradient(135deg, #fff4e6 0%, #ffe0b2 100%);
            border-radius: 8px;
            font-weight: 700;
            font-size: 1.2em;
            color: #e65100;
        }

        .rating-info {
            display: flex;
            flex-direction: column;
            gap: 3px;
        }

        .rating-value {
            font-size: 1em;
            font-weight: 700;
            color: #1a252f;
        }

        .rating-count {
            font-size: 0.85em;
            color: #7f8c8d;
        }

        .score-section {
            background: linear-gradient(135deg, #f0f7ff 0%, #e3f2fd 100%);
            padding: 14px;
            border-radius: 8px;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .score-icon {
            font-size: 1.8em;
        }

        .score-info {
            display: flex;
            flex-direction: column;
            gap: 2px;
        }

        .score-label {
            font-size: 0.8em;
            color: #0066cc;
            text-transform: uppercase;
            letter-spacing: 0.3px;
            font-weight: 600;
        }

        .score-value {
            font-size: 1.4em;
            font-weight: 700;
            color: #0052a3;
        }

        .card-footer {
            padding: 16px 20px;
            background: #fafbfc;
            border-top: 1px solid #f0f2f5;
            display: flex;
            gap: 10px;
        }

        .btn-compare {
            flex: 1;
            padding: 10px;
            background: white;
            border: 2px solid #0066cc;
            color: #0066cc;
            border-radius: 6px;
            font-size: 0.9em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
        }

        .btn-compare:hover {
            background: #f0f7ff;
        }

        .btn-compare.selected {
            background: #0066cc;
            color: white;
        }

        .comparison-panel {
            display: none;
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: white;
            border-top: 3px solid #0066cc;
            box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.15);
            max-height: 70vh;
            overflow-y: auto;
            animation: slideUp 0.3s ease;
            z-index: 1000;
        }

        @keyframes slideUp {
            from {
                transform: translateY(100%);
            }
            to {
                transform: translateY(0);
            }
        }

        .comparison-panel.active {
            display: block;
        }

        .comparison-header {
            padding: 20px;
            border-bottom: 2px solid #f0f2f5;
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: linear-gradient(135deg, #fafbfc 0%, #f5f7fa 100%);
            position: sticky;
            top: 0;
        }

        .comparison-header h2 {
            font-size: 1.3em;
            color: #1a252f;
            font-weight: 700;
        }

        .close-comparison {
            background: none;
            border: none;
            font-size: 1.5em;
            cursor: pointer;
            color: #546e7a;
            transition: all 0.2s ease;
        }

        .close-comparison:hover {
            color: #1a252f;
            transform: rotate(90deg);
        }

        .comparison-content {
            padding: 20px;
        }

        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
        }

        .comparison-table th {
            text-align: left;
            padding: 14px;
            background: #f5f7fa;
            border-bottom: 2px solid #e0e6ed;
            font-weight: 700;
            color: #1a252f;
            font-size: 0.95em;
        }

        .comparison-table td {
            padding: 14px;
            border-bottom: 1px solid #f0f2f5;
            color: #2c3e50;
        }

        .comparison-table tr:hover {
            background: #fafbfc;
        }

        .comparison-attr {
            font-weight: 600;
            color: #546e7a;
            min-width: 150px;
        }

        .comparison-value {
            font-weight: 500;
            color: #1a252f;
        }

        .price-highlight {
            color: #0066cc;
            font-weight: 700;
            font-size: 1.1em;
        }

        .empty-state {
            text-align: center;
            padding: 40px 20px;
            color: #546e7a;
        }

        .empty-state-icon {
            font-size: 3em;
            margin-bottom: 15px;
        }

        .empty-state-text {
            font-size: 1.1em;
            margin-bottom: 10px;
            color: #1a252f;
            font-weight: 600;
        }

        .table-view {
            display: none;
        }

        .table-view.active {
            display: block;
        }

        .offers-table {
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);