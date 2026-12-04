<?php
// Copy of Code Snippets snippet 26 "AP3: new design (header, footer, home page)" as it runs on aquapond.co.uk.
// The live code is edited in WP admin > Snippets; keep this copy in step when it changes.

// AP3 new design (lily pad logo, white header, dark footer, new home page).
// Files live in wp-content/uploads/ap3/ and are built from wordpress/ap3/ in the site's Git repo.
// [ap3 part="header|home|footer"] is used by the Bricks templates "Header – AP3", "Footer – AP3" and the Home page.
// The design's CSS and JS load only while the option ap3_live is 1. Roll back: see option ap3_rollback.
add_shortcode( 'ap3', function ( $atts ) {
	$a    = shortcode_atts( array( 'part' => '' ), $atts );
	$part = preg_replace( '/[^a-z]/', '', $a['part'] );
	$file = WP_CONTENT_DIR . '/uploads/ap3/' . $part . '.html';
	if ( ! $part || ! is_readable( $file ) ) {
		return '';
	}
	$html = file_get_contents( $file );
	if ( 'home' === $part ) {
		$html = str_replace( '{{FORM_HERO}}', do_shortcode( '[bricks_template id="12111"]' ), $html );
		$html = str_replace( '{{FORM_QUOTE}}', do_shortcode( '[bricks_template id="12112"]' ), $html );
	}
	return $html;
} );
add_action( 'wp_enqueue_scripts', function () {
	if ( ! get_option( 'ap3_live' ) && ! isset( $_GET['ap3preview'] ) ) {
		return;
	}
	$d = WP_CONTENT_DIR . '/uploads/ap3/';
	$u = content_url( '/uploads/ap3/' );
	wp_enqueue_style( 'ap3', $u . 'ap3.css', array(), filemtime( $d . 'ap3.css' ) );
	if ( ! is_front_page() && ( get_option( 'ap3_inner' ) || isset( $_GET['ap3inner'] ) ) && is_readable( $d . 'ap3-inner.css' ) ) {
		wp_enqueue_style( 'ap3-inner', $u . 'ap3-inner.css', array( 'ap3' ), filemtime( $d . 'ap3-inner.css' ) );
	}
	if ( is_front_page() && is_readable( $d . 'ap3-cookie.css' ) ) {
		wp_enqueue_style( 'ap3-cookie', $u . 'ap3-cookie.css', array( 'ap3' ), filemtime( $d . 'ap3-cookie.css' ) );
	}
	wp_enqueue_script( 'ap3', $u . 'ap3.js', array(), filemtime( $d . 'ap3.js' ), true );
}, 20 );
add_action( 'wp_head', function () {
	if ( ! get_option( 'ap3_live' ) ) {
		return;
	}
	echo '<link rel="preload" href="' . esc_url( content_url( '/uploads/ap3/fonts/inter-latin-wght-normal.woff2' ) ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
}, 2 );

// ap3_native_lazy: Bricks lazy load is off (it relied on bricks.min.js, which WP Rocket delays until the visitor
// interacts). Give every <img> without a loading attribute the browser's own loading="lazy" instead.
add_action( 'template_redirect', function () {
	if ( is_admin() || wp_doing_ajax() || is_feed() || isset( $_GET['bricks'] ) ) {
		return;
	}
	ob_start( function ( $html ) {
		return preg_replace( '/<img\b(?![^>]*\sloading=)/i', '<img loading="lazy" decoding="async"', $html );
	} );
}, 1 );
