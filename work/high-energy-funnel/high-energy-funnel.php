<?php
/**
 * Plugin Name: High Energy Funnel
 * Description: Funnel a 3 step per offerte luce fittizie con chatbot laterale OpenAI.
 * Version: 1.0.0
 * Author: High
 */

if (!defined('ABSPATH')) {
    exit;
}

final class High_Energy_Funnel {
    private const VERSION = '1.0.0';

    public static function boot(): void {
        static $instance = null;
        if ($instance === null) {
            $instance = new self();
        }
    }

    private function __construct() {
        add_shortcode('high_energy_funnel', [$this, 'render_shortcode']);
        add_action('wp_enqueue_scripts', [$this, 'register_assets']);

        add_action('rest_api_init', [$this, 'register_rest_routes']);

        add_action('admin_menu', [$this, 'register_admin_menu']);
        add_action('admin_init', [$this, 'register_settings']);
    }

    public function register_assets(): void {
        $base_url = plugin_dir_url(__FILE__);

        wp_register_style(
            'high-energy-funnel',
            $base_url . 'assets/high-funnel.css',
            [],
            self::VERSION
        );

        wp_register_script(
            'high-energy-funnel',
            $base_url . 'assets/high-funnel.js',
            [],
            self::VERSION,
            true
        );
    }

    public function render_shortcode(): string {
        wp_enqueue_style('high-energy-funnel');
        wp_enqueue_script('high-energy-funnel');

        wp_localize_script('high-energy-funnel', 'HighEnergyFunnelConfig', [
            'chatEndpoint' => esc_url_raw(rest_url('high-funnel/v1/chat')),
            'restNonce' => wp_create_nonce('wp_rest'),
            'chatEnabled' => $this->has_openai_key(),
        ]);

        ob_start();
        ?>
        <section class="hef-shell" aria-label="Comparatore offerte luce">
          <div class="hef-main">
            <header class="hef-hero">
              <p class="hef-badge">Comparatore luce demo</p>
              <h1>Confronta la tua prossima offerta in 3 step</h1>
              <p class="hef-subtitle">Compila i passaggi e ottieni 3 offerte fittizie stimate sui tuoi consumi.</p>
            </header>

            <nav class="hef-stepper" aria-label="Progressione modulo">
              <button type="button" class="hef-step active" data-step-target="1">1. Bolletta</button>
              <button type="button" class="hef-step" data-step-target="2" disabled>2. Consumi</button>
              <button type="button" class="hef-step" data-step-target="3" disabled>3. Offerte</button>
            </nav>

            <section class="hef-card active" data-step="1">
              <h2>Dati bolletta</h2>
              <form id="hef-form-1" novalidate>
                <div class="hef-grid hef-grid-2">
                  <label>
                    Nome e cognome
                    <input type="text" name="fullName" required placeholder="Es. Mario Rossi">
                  </label>
                  <label>
                    Email
                    <input type="email" name="email" required placeholder="nome@email.it">
                  </label>
                  <label>
                    Spesa media mensile (EUR)
                    <input type="number" name="monthlyBill" min="20" max="500" step="1" required placeholder="Es. 95">
                  </label>
                  <label>
                    Potenza contatore
                    <select name="meterPower" required>
                      <option value="">Seleziona</option>
                      <option value="3">3 kW</option>
                      <option value="4.5">4.5 kW</option>
                      <option value="6">6 kW</option>
                    </select>
                  </label>
                </div>

                <div class="hef-city-box">
                  <p class="hef-field-label">Seleziona citta</p>
                  <div class="hef-city-grid" id="hef-city-grid">
                    <button type="button" class="hef-city" data-city="Milano">Milano</button>
                    <button type="button" class="hef-city" data-city="Roma">Roma</button>
                    <button type="button" class="hef-city" data-city="Napoli">Napoli</button>
                    <button type="button" class="hef-city" data-city="Torino">Torino</button>
                    <button type="button" class="hef-city" data-city="Bologna">Bologna</button>
                    <button type="button" class="hef-city" data-city="Bari">Bari</button>
                  </div>
                  <input type="hidden" name="city" id="hef-city-input" required>
                </div>

                <p class="hef-error" id="hef-error-1"></p>
                <button type="submit" class="hef-btn hef-btn-primary">Avanti</button>
              </form>
            </section>

            <section class="hef-card" data-step="2">
              <h2>Stima consumi</h2>
              <form id="hef-form-2" novalidate>
                <div class="hef-grid hef-grid-2">
                  <fieldset>
                    <legend>Numero componenti famiglia</legend>
                    <label><input type="radio" name="people" value="1" required> 1 persona</label>
                    <label><input type="radio" name="people" value="2"> 2 persone</label>
                    <label><input type="radio" name="people" value="3"> 3 persone</label>
                    <label><input type="radio" name="people" value="4"> 4+ persone</label>
                  </fieldset>

                  <fieldset>
                    <legend>Uso prevalente in casa</legend>
                    <label><input type="radio" name="usage" value="base" required> Solo essenziale</label>
                    <label><input type="radio" name="usage" value="smart"> Media tecnologia</label>
                    <label><input type="radio" name="usage" value="full"> Uso intenso</label>
                  </fieldset>
                </div>

                <fieldset>
                  <legend>Dispositivi presenti</legend>
                  <div class="hef-grid hef-grid-3">
                    <label><input type="checkbox" name="devices" value="clima"> Condizionatore</label>
                    <label><input type="checkbox" name="devices" value="asciugatrice"> Asciugatrice</label>
                    <label><input type="checkbox" name="devices" value="induzione"> Piano a induzione</label>
                    <label><input type="checkbox" name="devices" value="pompa"> Pompa di calore</label>
                    <label><input type="checkbox" name="devices" value="pc"> PC fisso</label>
                    <label><input type="checkbox" name="devices" value="ev"> Auto elettrica</label>
                  </div>
                </fieldset>

                <div class="hef-estimate" id="hef-estimate">Completa le scelte e clicca Avanti.</div>
                <p class="hef-error" id="hef-error-2"></p>

                <div class="hef-actions">
                  <button type="button" class="hef-btn hef-btn-secondary" id="hef-back-1">Indietro</button>
                  <button type="submit" class="hef-btn hef-btn-primary">Avanti</button>
                </div>
              </form>
            </section>

            <section class="hef-card" data-step="3">
              <h2>Le tue 3 offerte luce fittizie</h2>
              <p class="hef-subtitle" id="hef-summary"></p>
              <div class="hef-offers" id="hef-offers"></div>
              <div class="hef-actions">
                <button type="button" class="hef-btn hef-btn-secondary" id="hef-back-2">Indietro</button>
                <button type="button" class="hef-btn hef-btn-primary" id="hef-restart">Ricomincia</button>
              </div>
            </section>
          </div>

          <aside class="hef-chat" aria-label="Chatbot assistente energia">
            <div class="hef-chat-header">
              <h3>Assistente Energia</h3>
              <span class="hef-status">online</span>
            </div>
            <div class="hef-chat-messages" id="hef-chat-messages" role="log" aria-live="polite"></div>
            <form id="hef-chat-form" class="hef-chat-input">
              <input type="text" id="hef-chat-input" placeholder="Scrivi una domanda" required>
              <button type="submit">Invia</button>
            </form>
          </aside>
        </section>
        <?php
        return (string) ob_get_clean();
    }

    public function register_rest_routes(): void {
        register_rest_route('high-funnel/v1', '/chat', [
            'methods' => WP_REST_Server::CREATABLE,
            'callback' => [$this, 'handle_chat'],
            'permission_callback' => '__return_true',
        ]);
    }

    public function handle_chat(WP_REST_Request $request) {
        if ($this->is_rate_limited()) {
            return new WP_Error('rate_limited', 'Troppi messaggi. Riprova tra poco.', ['status' => 429]);
        }

        $message = sanitize_text_field((string) $request->get_param('message'));
        if ($message === '') {
            return new WP_Error('empty_message', 'Messaggio vuoto.', ['status' => 400]);
        }

        $context = $request->get_param('context');
        $reply = $this->generate_reply($message, is_array($context) ? $context : []);

        return rest_ensure_response([
            'reply' => $reply,
        ]);
    }

    private function generate_reply(string $message, array $context): string {
        $api_key = trim((string) get_option('high_funnel_openai_key', ''));
        if ($api_key === '') {
            return $this->local_fallback_reply($message, $context);
        }

        $safe_context = [
            'city' => sanitize_text_field((string) ($context['city'] ?? '')),
            'estimatedKwhYear' => (int) ($context['estimatedKwhYear'] ?? 0),
            'estimatedKwhMonth' => (int) ($context['estimatedKwhMonth'] ?? 0),
            'bestOfferName' => sanitize_text_field((string) ($context['bestOfferName'] ?? '')),
            'bestOfferPrice' => sanitize_text_field((string) ($context['bestOfferPrice'] ?? '')),
        ];

        $system_prompt = 'Sei un assistente per un comparatore luce italiano. Rispondi in italiano, massimo 80 parole, tono chiaro e pratico. Non inventare dati non presenti. Se mancano dati, chiedi un dettaglio utile.';

        $context_line = sprintf(
            'Contesto utente: citta=%s; kWh_mese=%d; kWh_anno=%d; offerta_migliore=%s; prezzo_migliore=%s',
            $safe_context['city'] !== '' ? $safe_context['city'] : 'n/d',
            $safe_context['estimatedKwhMonth'],
            $safe_context['estimatedKwhYear'],
            $safe_context['bestOfferName'] !== '' ? $safe_context['bestOfferName'] : 'n/d',
            $safe_context['bestOfferPrice'] !== '' ? $safe_context['bestOfferPrice'] : 'n/d'
        );

        $model = sanitize_text_field((string) get_option('high_funnel_openai_model', 'gpt-4.1-mini'));
        if ($model === '') {
            $model = 'gpt-4.1-mini';
        }

        $payload = [
            'model' => $model,
            'input' => [
                [
                    'role' => 'system',
                    'content' => [
                        [
                            'type' => 'input_text',
                            'text' => $system_prompt,
                        ],
                    ],
                ],
                [
                    'role' => 'user',
                    'content' => [
                        [
                            'type' => 'input_text',
                            'text' => $context_line . "\nDomanda utente: " . $message,
                        ],
                    ],
                ],
            ],
            'max_output_tokens' => 220,
            'temperature' => 0.3,
        ];

        $response = wp_remote_post('https://api.openai.com/v1/responses', [
            'timeout' => 20,
            'headers' => [
                'Authorization' => 'Bearer ' . $api_key,
                'Content-Type' => 'application/json',
            ],
            'body' => wp_json_encode($payload),
        ]);

        if (is_wp_error($response)) {
            return 'Al momento il chatbot non e raggiungibile. Riprova tra poco.';
        }

        $status = (int) wp_remote_retrieve_response_code($response);
        $body = (string) wp_remote_retrieve_body($response);
        $data = json_decode($body, true);

        if ($status < 200 || $status > 299 || !is_array($data)) {
            return 'Servizio temporaneamente non disponibile. Riprova tra qualche minuto.';
        }

        $reply = $this->extract_openai_reply($data);
        if ($reply === '') {
            return 'Non ho una risposta utile adesso. Puoi riformulare in modo piu specifico?';
        }

        return $reply;
    }

    private function extract_openai_reply(array $data): string {
        if (!empty($data['output_text']) && is_string($data['output_text'])) {
            return sanitize_text_field($data['output_text']);
        }

        if (!empty($data['output']) && is_array($data['output'])) {
            foreach ($data['output'] as $item) {
                if (empty($item['content']) || !is_array($item['content'])) {
                    continue;
                }
                foreach ($item['content'] as $content) {
                    if (!empty($content['text']) && is_string($content['text'])) {
                        return sanitize_text_field($content['text']);
                    }
                }
            }
        }

        return '';
    }

    private function local_fallback_reply(string $message, array $context): string {
        $normalized = function_exists('mb_strtolower') ? mb_strtolower($message) : strtolower($message);
        $normalized = trim($normalized);

        if ($normalized === '') {
            return 'Scrivimi una domanda su consumi o offerte.';
        }

        if (strpos($normalized, 'consumo') !== false || strpos($normalized, 'kwh') !== false) {
            $year = (int) ($context['estimatedKwhYear'] ?? 0);
            $month = (int) ($context['estimatedKwhMonth'] ?? 0);
            if ($year > 0 && $month > 0) {
                return sprintf('Stima attuale: circa %d kWh/mese, cioe %d kWh/anno.', $month, $year);
            }
            return 'Completa il secondo step per ottenere la stima dei kWh.';
        }

        if (strpos($normalized, 'offerta') !== false || strpos($normalized, 'prezzo') !== false) {
            $offer = sanitize_text_field((string) ($context['bestOfferName'] ?? ''));
            $price = sanitize_text_field((string) ($context['bestOfferPrice'] ?? ''));
            if ($offer !== '') {
                return sprintf('Al momento la piu conveniente e %s (%s al mese).', $offer, $price !== '' ? $price : 'prezzo stimato disponibile nello step 3');
            }
            return 'Vai allo step 3 e ti mostro le 3 offerte fittizie ordinate.';
        }

        if (strpos($normalized, 'ciao') !== false) {
            return 'Ciao, posso aiutarti su stima consumi e confronto offerte.';
        }

        return 'Posso aiutarti su kWh stimati, citta selezionata e differenze tra le tre offerte.';
    }

    private function is_rate_limited(): bool {
        $ip = isset($_SERVER['REMOTE_ADDR']) ? sanitize_text_field((string) $_SERVER['REMOTE_ADDR']) : 'unknown';
        $key = 'hef_chat_rl_' . md5($ip);
        $count = (int) get_transient($key);

        if ($count >= 25) {
            return true;
        }

        set_transient($key, $count + 1, 10 * MINUTE_IN_SECONDS);
        return false;
    }

    private function has_openai_key(): bool {
        return trim((string) get_option('high_funnel_openai_key', '')) !== '';
    }

    public function register_admin_menu(): void {
        add_options_page(
            'High Energy Funnel',
            'High Energy Funnel',
            'manage_options',
            'high-energy-funnel',
            [$this, 'render_admin_page']
        );
    }

    public function register_settings(): void {
        register_setting('high_energy_funnel_settings', 'high_funnel_openai_key', [
            'type' => 'string',
            'sanitize_callback' => [$this, 'sanitize_key'],
            'default' => '',
        ]);

        register_setting('high_energy_funnel_settings', 'high_funnel_openai_model', [
            'type' => 'string',
            'sanitize_callback' => [$this, 'sanitize_model'],
            'default' => 'gpt-4.1-mini',
        ]);
    }

    public function sanitize_key(string $value): string {
        return trim($value);
    }

    public function sanitize_model(string $value): string {
        $value = sanitize_text_field(trim($value));
        return $value !== '' ? $value : 'gpt-4.1-mini';
    }

    public function render_admin_page(): void {
        if (!current_user_can('manage_options')) {
            return;
        }

        $model = sanitize_text_field((string) get_option('high_funnel_openai_model', 'gpt-4.1-mini'));
        ?>
        <div class="wrap">
          <h1>High Energy Funnel</h1>
          <p>Imposta API key OpenAI e modello del chatbot.</p>

          <form method="post" action="options.php">
            <?php settings_fields('high_energy_funnel_settings'); ?>
            <table class="form-table" role="presentation">
              <tr>
                <th scope="row"><label for="high_funnel_openai_key">OpenAI API Key</label></th>
                <td>
                  <input
                    name="high_funnel_openai_key"
                    type="password"
                    id="high_funnel_openai_key"
                    value="<?php echo esc_attr((string) get_option('high_funnel_openai_key', '')); ?>"
                    class="regular-text"
                    autocomplete="off"
                  >
                  <p class="description">La chiave resta lato server, non viene esposta nel frontend.</p>
                </td>
              </tr>
              <tr>
                <th scope="row"><label for="high_funnel_openai_model">Modello</label></th>
                <td>
                  <input
                    name="high_funnel_openai_model"
                    type="text"
                    id="high_funnel_openai_model"
                    value="<?php echo esc_attr($model); ?>"
                    class="regular-text"
                  >
                  <p class="description">Esempio: gpt-4.1-mini</p>
                </td>
              </tr>
            </table>

            <?php submit_button('Salva impostazioni'); ?>
          </form>
        </div>
        <?php
    }
}

High_Energy_Funnel::boot();
