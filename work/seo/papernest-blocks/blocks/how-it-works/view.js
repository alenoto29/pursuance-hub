/**
 * Frontend animation: papernest/how-it-works
 *
 * Dependencies: gsap, gsap-scroll-trigger (registered in papernest-blocks.php)
 */

/* global gsap, ScrollTrigger */

( function () {
	'use strict';

	const section = document.querySelector( '.ppn-how' );
	if ( ! section || typeof gsap === 'undefined' ) return;

	gsap.registerPlugin( ScrollTrigger );

	gsap.to( '.ppn-how__card', {
		opacity: 1,
		y: 0,
		duration: 0.7,
		stagger: 0.15,
		ease: 'power3.out',
		scrollTrigger: {
			trigger: '.ppn-how__grid',
			start: 'top 75%',
		},
	} );
} )();
