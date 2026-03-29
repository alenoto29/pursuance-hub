<?php
/**
 * Papernest Animated Blocks — registrazione da tema.
 *
 * Aggiungere in functions.php del tema:
 *   require_once get_theme_file_path( 'blocks/papernest-blocks.php' );
 *
 * Struttura attesa dentro il tema:
 *   blocks/
 *   ├── papernest-blocks.php   ← questo file
 *   ├── hero-animated/
 *   │   ├── block.json
 *   │   ├── render.php
 *   │   ├── style.scss
 *   │   └── view.js
 *   └── how-it-works/
 *       ├── block.json
 *       ├── render.php
 *       ├── style.scss
 *       └── view.js
 */

defined( 'ABSPATH' ) || exit;

add_action( 'init', function () {

	/* --- GSAP + ScrollTrigger (CDN) --- */
	wp_register_script(
		'gsap',
		'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js',
		[],
		'3.12.5',
		true
	);

	wp_register_script(
		'gsap-scroll-trigger',
		'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/ScrollTrigger.min.js',
		[ 'gsap' ],
		'3.12.5',
		true
	);

	/* --- View scripts con dipendenza GSAP --- */
	wp_register_script(
		'ppn-hero-animated-view',
		get_theme_file_uri( 'blocks/hero-animated/view.js' ),
		[ 'gsap' ],
		'1.0.0',
		true
	);

	wp_register_script(
		'ppn-how-it-works-view',
		get_theme_file_uri( 'blocks/how-it-works/view.js' ),
		[ 'gsap', 'gsap-scroll-trigger' ],
		'1.0.0',
		true
	);

	/* --- Registra blocchi --- */
	register_block_type( get_theme_file_path( 'blocks/hero-animated' ) );
	register_block_type( get_theme_file_path( 'blocks/how-it-works' ) );
} );
