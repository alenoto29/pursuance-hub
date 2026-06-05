<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Confronto Offerte Luce - Papernest</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        :root {
            --primary-color: #007bff;
            --primary-dark: #0056b3;
            --secondary-color: #6c757d;
            --background-light: #f8f9fa;
            --text-color: #343a40;
            --text-light: #6c757d;
            --border-color: #dee2e6;
            --card-background: #ffffff;
            --shadow-light: rgba(0, 0, 0, 0.05);
            --star-color: #ffc107;
            --compare-badge: #28a745;
            --score-high: #28a745;
            --score-medium: #ffc107;
            --score-low: #dc3545;
        }

        body {
            font-family: 'Inter', sans-serif;
            margin: 0;
            padding: 0;
            background-color: var(--background-light);
            color: var(--text-color);
            line-height: 1.6;
        }

        .container {
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1.5rem;
        }

        h1 {
            font-size: 2.5rem;
            color: var(--primary-dark);
            text-align: center;
            margin-bottom: 2rem;
            font-weight: 700;
        }

        .controls {
            background-color: var(--card-background);
            padding: 1.5rem;
            border-radius: 8px;
            box-shadow: 0 4px 15px var(--shadow-light);
            margin-bottom: 2rem;
            display: flex;
            flex-wrap: wrap;
            gap: 1.5rem;
            align-items: center;
            justify-content: center;
        }

        .control-group {
            display: flex;
            flex-direction: column;
            min-width: 150px;
        }

        .control-group label {
            font-weight: 600;
            margin-bottom: 0.5rem;
            color: var(--text-color);
        }

        .control-group select,
        .control-group button {
            padding: 0.75rem 1rem;
            border: 1px solid var(--border-color);
            border-radius: 4px;
            font-size: 1rem;
            background-color: var(--card-background);
            color: var(--text-color);
            appearance: none;
            -webkit-appearance: none;
            -moz-appearance: none;
            background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='8' height='8' viewBox='0 0 8 8'%3E%3Cpath fill='%236c757d' d='M4 0L0 4h8z' transform='rotate(180 4 4)' /%3E%3C/svg%3E");
            background-repeat: no-repeat;
            background-position: right 1rem center;
            background-size: 0.6em;
            cursor: pointer;
        }

        .control-group select:focus,
        .control-group button:focus {
            outline: none;
            border-color: var(--primary-color);
            box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25);
        }

        .checkbox-group {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-top: 0.5rem;
        }

        .checkbox-group input[type="checkbox"] {
            -webkit-appearance: none;
            -moz-appearance: none;
            appearance: none;
            width: 20px;
            height: 20px;
            border: 2px solid var(--primary-color);
            border-radius: 4px;
            outline: none;
            cursor: pointer;
            position: relative;
            background-color: var(--card-background);
        }

        .checkbox-group input[type="checkbox"]:checked {
            background-color: var(--primary-color);
            border-color: var(--primary-color);
        }

        .checkbox-group input[type="checkbox"]:checked::before {
            content: '✔';
            display: block;
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            font-size: 14px;
        }

        .checkbox-group label {
            margin-bottom: 0;
            font-weight: 400;
        }

        .offers-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 2rem;
            margin-top: 2rem;
        }

        .offer-card {
            background-color: var(--card-background);
            border-radius: 8px;
            box-shadow: 0 4px 15px var(--shadow-light);
            overflow: hidden;
            transition: transform 0.2s ease-in-out, box-shadow 0.2s ease-in-out;
            display: flex;
            flex-direction: column;
            position: relative;
        }

        .offer-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
        }

        .offer-header {
            background-color: var(--primary-color);
            color: white;
            padding: 1.5rem;
            text-align: center;
            position: relative;
        }

        .offer-header h3 {
            margin: 0;
            font-size: 1.5rem;
            font-weight: 600;
        }

        .offer-header p {
            margin: 0.5rem 0 0;
            font-size: 0.9rem;
            opacity: 0.9;
        }

        .offer-body {
            padding: 1.5rem;
            flex-grow: 1;
            display: flex;
            flex-direction: column;
        }

        .offer-detail {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem 0;
            border-bottom: 1px dashed var(--border-color);
        }
        .offer-detail:last-of-type {
            border-bottom: none;
        }

        .offer-detail strong {
            font-weight: 600;
            color: var(--text-color);
            flex-shrink: 0;
        }

        .offer-detail span {
            color: var(--text-light);
            text-align: right;
            flex-grow: 1;
        }

        .price-highlight {
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--primary-dark);
            margin-top: 1rem;
            text-align: center;
        }
        .price-highlight small {
            font-size: 0.8em;
            color: var(--text-light);
            font-weight: 400;
        }

        .star-rating {
            color: var(--star-color);
            display: inline-block;
        }

        .star-rating span {
            color: var(--text-light);
        }

        .punteggio-editoriale {
            font-size: 1.1rem;
            font-weight: 600;
            margin-top: 1rem;
            padding: 0.5rem 0;
            text-align: center;
            border-top: 1px solid var(--border-color);
            color: var(--text-color);
        }
        .punteggio-editoriale .score-value {
            font-size: 1.5rem;
            font-weight: 700;
            margin-left: 0.5rem;
        }
        .punteggio-editoriale.high .score-value { color: var(--score-high); }
        .punteggio-editoriale.medium .score-value { color: var(--score-medium); }
        .punteggio-editoriale.low .score-value { color: var(--score-low); }


        .compare-checkbox {
            position: absolute;
            top: 10px;
            right: 10px;
            z-index: 10;
        }
        .compare-checkbox input[type="checkbox"] {
            -webkit-appearance: none;
            -moz-appearance: none;
            appearance: none;
            width: 24px;
            height: 24px;
            border: 2px solid white;
            border-radius: 50%;
            outline: none;
            cursor: pointer;
            position: relative;
            background-color: rgba(255,255,255,0.2);
            transition: background-color 0.2s;
        }

        .compare-checkbox input[type="checkbox"]:checked {
            background-color: var(--compare-badge);
            border-color: var(--compare-badge);
        }
        .compare-checkbox input[type="checkbox"]:checked::before {
            content: '✔';
            display: block;
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            font-size: 14px;
            font-weight: bold;
        }


        .comparison-panel {
            position: fixed;
            bottom: 0;
            left: 0;
            width: 100%;
            background-color: var(--primary-color);
            color: white;
            padding: 1rem 1.5rem;
            box-shadow: 0 -4px 15px var(--shadow-light);
            display: flex;
            justify-content: space-between;
            align-items: center;
            transform: translateY(100%);
            transition: transform 0.3s ease-in-out;
            z-index: 1000;
        }

        .comparison-panel.visible {
            transform: translateY(0);
        }

        .comparison-panel__offers {
            display: flex;
            gap: 1rem;
            flex-wrap: wrap;
            align-items: center;
        }

        .comparison-panel__offer-item {
            background-color: rgba(255, 255, 255, 0.2);
            padding: 0.5rem 1rem;
            border-radius: 20px;
            font-size: 0.9rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .comparison-panel__offer-item .remove-btn {
            background: none;
            border: none;
            color: white;
            font-size: 1.1rem;
            cursor: pointer;
            padding: 0;
            line-height: 1;
        }

        .comparison-panel__button {
            background-color: white;
            color: var(--primary-dark);
            border: none;
            padding: 0.8rem 1.5rem;
            border-radius: 4px;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: background-color 0.2s, color 0.2s;
        }

        .comparison-panel__button:hover {
            background-color: #e2e6ea;
        }

        .modal {
            display: none;
            position: fixed;
            z-index: 1001;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            overflow: auto;
            background-color: rgba(0,0,0,0.6);
            backdrop-filter: blur(5px);
            -webkit-backdrop-filter: blur(5px);
            justify-content: center;
            align-items: center;
        }

        .modal-content {
            background-color: var(--card-background);
            margin: auto;
            padding: 2rem;
            border-radius: 10px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.2);
            width: 90%;
            max-width: 1000px;
            position: relative;
            display: flex;
            flex-direction: column;
        }

        .close-button {
            color: var(--secondary-color);
            position: absolute;
            right: 1rem;
            top: 1rem;
            font-size: 2rem;
            font-weight: bold;
            cursor: pointer;
        }

        .comparison-table-wrapper {
            overflow-x: auto;
            margin-top: 1rem;
        }

        .comparison-table {
            width: 100%;
            border-collapse: collapse;
            min-width: 600px;
        }

        .comparison-table th,
        .comparison-table td {
            border: 1px solid var(--border-color);
            padding: 1rem;
            text-align: left;
        }

        .comparison-table th {
            background-color: var(--background-light);
            font-weight: 600;
            color: var(--primary-dark);
            position: sticky;
            left: 0;
            z-index: 1;
        }

        .comparison-table td {
            color: var(--text-color);
            vertical-align: top;
        }

        .comparison-table tbody tr:nth-child(even) {
            background-color: #f0f4f7;
        }

        .comparison-table .feature {
            font-weight: 600;
            white-space: nowrap;
        }

        .comparison-table .score {
            font-weight: 700;
        }
        .comparison-table .score.high { color: var(--score-high); }
        .comparison-table .score.medium { color: var(--score-medium); }
        .comparison-table .score.low { color: var(--score-low); }

        .comparison-table .star-rating {
            font-size: 1.1em;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .container {
                padding: 0 1rem;
            }

            h1 {
                font-size: 2rem;
            }

            .controls {
                flex-direction: column;
                align-items: stretch;
                padding: 1rem;
            }

            .control-group {
                min-width: unset;
                width: 100%;
            }

            .offers-grid {
                grid-template-columns: 1fr;
            }

            .offer-card {
                margin-bottom: 1rem;
            }

            .comparison-panel {
                flex-direction: column;
                padding: 1rem;
                gap: 