/**
 * Frontend animation: papernest/hero-animated
 *
 * Dependencies: gsap, gsap-scroll-trigger (registered in papernest-blocks.php)
 */

/* global gsap */

( function () {
	'use strict';

	const hero = document.querySelector( '.ppn-hero' );
	if ( ! hero || typeof gsap === 'undefined' ) return;

	gsap.registerPlugin( ScrollTrigger );

	const tl = gsap.timeline( { defaults: { ease: 'power4.out' } } );

	tl.to( '.ppn-hero__eyebrow', { opacity: 1, y: 0, duration: 0.8 } )
	  .to(
		'.ppn-hero__char',
		{
			y: 0,
			duration: 0.7,
			stagger: 0.035,
			ease: 'power3.out',
		},
		'-=0.4'
	  )
	  .to( '.ppn-hero__subtitle', { opacity: 1, y: 0, duration: 0.7 }, '-=0.3' )
	  .to( '.ppn-hero__cta-group', { opacity: 1, y: 0, duration: 0.6 }, '-=0.3' )
	  .to( '.ppn-hero__scroll-indicator', { opacity: 1, duration: 0.6 }, '-=0.2' );
} )();
