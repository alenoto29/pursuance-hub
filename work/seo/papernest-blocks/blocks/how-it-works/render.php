<?php
/**
 * Render: papernest/how-it-works
 *
 * @var array    $attributes
 * @var string   $content
 * @var WP_Block $block
 */
defined( 'ABSPATH' ) || exit;

$label = $attributes['label'] ?? '';
$title = $attributes['title'] ?? '';
$steps = $attributes['steps'] ?? [];

$wrapper_attrs = get_block_wrapper_attributes( [
	'class' => 'ppn-how',
	'id'    => 'ppn-how',
] );
?>

<section <?php echo $wrapper_attrs; ?>>
	<div class="ppn-how__inner">
		<?php if ( $label ) : ?>
			<p class="ppn-how__label"><?php echo esc_html( $label ); ?></p>
		<?php endif; ?>

		<?php if ( $title ) : ?>
			<h2 class="ppn-how__title"><?php echo nl2br( esc_html( $title ) ); ?></h2>
		<?php endif; ?>

		<?php if ( ! empty( $steps ) ) : ?>
			<div class="ppn-how__grid">
				<?php foreach ( $steps as $step ) : ?>
					<div class="ppn-how__card">
						<div class="ppn-how__card-number"><?php echo esc_html( $step['number'] ?? '' ); ?></div>
						<div class="ppn-how__card-icon"><?php echo esc_html( $step['icon'] ?? '' ); ?></div>
						<h3 class="ppn-how__card-heading"><?php echo esc_html( $step['heading'] ?? '' ); ?></h3>
						<p class="ppn-how__card-text"><?php echo esc_html( $step['text'] ?? '' ); ?></p>
					</div>
				<?php endforeach; ?>
			</div>
		<?php endif; ?>
	</div>
</section>
