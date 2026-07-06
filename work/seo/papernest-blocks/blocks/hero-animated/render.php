<?php
/**
 * Render: papernest/hero-animated
 *
 * @var array    $attributes
 * @var string   $content
 * @var WP_Block $block
 */
defined( 'ABSPATH' ) || exit;

/* --- Helper: testo → <span class="char"> per ogni carattere --- */
function ppn_hero_split_chars( string $text, string $accent = '' ): string {
	$words = explode( ' ', $text );
	$html  = '';

	foreach ( $words as $i => $word ) {
		if ( $i > 0 ) {
			$html .= '<span class="ppn-hero__spacer"></span>';
		}

		$is_accent = ( $accent !== '' && trim( $word ) === trim( $accent ) );
		$class     = 'ppn-hero__word' . ( $is_accent ? ' ppn-hero__word--accent' : '' );
		$html     .= '<span class="' . esc_attr( $class ) . '">';

		$chars = preg_split( '//u', $word, -1, PREG_SPLIT_NO_EMPTY );
		foreach ( $chars as $char ) {
			$html .= '<span class="ppn-hero__char">' . esc_html( $char ) . '</span>';
		}

		$html .= '</span>';
	}

	return $html;
}

$eyebrow    = $attributes['eyebrow'] ?? '';
$line1      = $attributes['titleLine1'] ?? '';
$line2      = $attributes['titleLine2'] ?? '';
$accent     = $attributes['titleLine2Accent'] ?? '';
$subtitle   = $attributes['subtitle'] ?? '';
$cta1_text  = $attributes['ctaPrimaryText'] ?? '';
$cta1_url   = $attributes['ctaPrimaryUrl'] ?? '#';
$cta2_text  = $attributes['ctaSecondaryText'] ?? '';
$cta2_url   = $attributes['ctaSecondaryUrl'] ?? '#';

$wrapper_attrs = get_block_wrapper_attributes( [
	'class' => 'ppn-hero',
	'id'    => 'ppn-hero',
] );
?>

<section <?php echo $wrapper_attrs; ?>>
	<div class="ppn-hero__bg"></div>
	<div class="ppn-hero__grid"></div>

	<div class="ppn-hero__content">
		<?php if ( $eyebrow ) : ?>
			<p class="ppn-hero__eyebrow"><?php echo esc_html( $eyebrow ); ?></p>
		<?php endif; ?>

		<h1 class="ppn-hero__title">
			<span class="ppn-hero__line"><?php echo ppn_hero_split_chars( $line1 ); ?></span>
			<br>
			<span class="ppn-hero__line"><?php echo ppn_hero_split_chars( $line2, $accent ); ?></span>
		</h1>

		<?php if ( $subtitle ) : ?>
			<p class="ppn-hero__subtitle"><?php echo esc_html( $subtitle ); ?></p>
		<?php endif; ?>

		<div class="ppn-hero__cta-group">
			<?php if ( $cta1_text ) : ?>
				<a href="<?php echo esc_url( $cta1_url ); ?>" class="ppn-hero__btn ppn-hero__btn--primary">
					<?php echo esc_html( $cta1_text ); ?>
				</a>
			<?php endif; ?>
			<?php if ( $cta2_text ) : ?>
				<a href="<?php echo esc_url( $cta2_url ); ?>" class="ppn-hero__btn ppn-hero__btn--ghost">
					<?php echo esc_html( $cta2_text ); ?>
				</a>
			<?php endif; ?>
		</div>
	</div>

	<div class="ppn-hero__scroll-indicator">
		<span>Scroll</span>
		<div class="ppn-hero__scroll-line"></div>
	</div>
</section>
