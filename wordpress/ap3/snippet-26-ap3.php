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
		$html = ap3_add_srcset( $html );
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

// ap3_add_srcset: the home page images are written with one fixed size. Add a srcset from the sizes WordPress
// already holds for each upload (same aspect ratio and file type, no wider than the original src), so
// smaller screens fetch a smaller file.
// Lookups are cached in transients (ap3_ss_*) for a week.
// Guarded: Code Snippets test-runs saved code in a request where the function already exists.
if ( ! function_exists( 'ap3_add_srcset' ) ) {
function ap3_add_srcset( $html ) {
	return preg_replace_callback( '/<img\b[^>]*>/i', function ( $m ) {
		$tag = $m[0];
		if ( false !== strpos( $tag, 'srcset=' ) || ! preg_match( '/\ssrc="(\/wp-content\/uploads\/([^"]+))"/', $tag, $s ) ) {
			return $tag;
		}
		$src = $s[1];
		$rel = $s[2];
		$key = 'ap3_ss_' . md5( $src );
		$ss  = get_transient( $key );
		if ( false === $ss ) {
			global $wpdb;
			$ss   = '';
			$stem = preg_replace( '/(-\d+x\d+)?\.\w+$/', '', $rel );
			$id   = $wpdb->get_var( $wpdb->prepare( "SELECT post_id FROM {$wpdb->postmeta} WHERE meta_key = '_wp_attached_file' AND meta_value LIKE %s LIMIT 1", $wpdb->esc_like( $stem ) . '.%' ) );
			$meta = $id ? wp_get_attachment_metadata( $id ) : null;
			if ( $meta && ! empty( $meta['width'] ) ) {
				$ext   = pathinfo( $rel, PATHINFO_EXTENSION );
				$dir   = dirname( $rel );
				$ratio = $meta['height'] / $meta['width'];
				$cands = array( array( $meta['width'], $meta['height'], basename( $meta['file'] ) ) );
				foreach ( (array) $meta['sizes'] as $sz ) {
					$cands[] = array( $sz['width'], $sz['height'], $sz['file'] );
				}
				$list = array();
				$maxw = preg_match( '/\swidth="(\d+)"/', $tag, $mw ) ? (int) $mw[1] : 0;
				foreach ( $cands as $c ) {
					// Never offer a file larger than the one the page was designed with.
					if ( abs( $c[1] / $c[0] - $ratio ) > 0.02 || ( $maxw && $c[0] > $maxw ) ) {
						continue;
					}
					$f = preg_replace( '/\.\w+$/', '.' . $ext, $c[2] );
					if ( is_readable( WP_CONTENT_DIR . '/uploads/' . $dir . '/' . $f ) ) {
						$list[ (int) $c[0] ] = '/wp-content/uploads/' . $dir . '/' . $f . ' ' . (int) $c[0] . 'w';
					}
				}
				ksort( $list );
				if ( count( $list ) > 1 ) {
					$ss = implode( ', ', $list );
				}
			}
			set_transient( $key, $ss, WEEK_IN_SECONDS );
		}
		if ( '' === $ss ) {
			return $tag;
		}
		if ( preg_match( '/\swidth="(\d+)"/', $tag, $w ) && (int) $w[1] <= 200 ) {
			$sizes = '48px';
		} elseif ( false !== strpos( $tag, 'class="after"' ) || preg_match( '/-1024x\d+\./', $src ) ) {
			$sizes = '(max-width: 900px) 94vw, 45vw';
		} else {
			$sizes = '(max-width: 767px) 92vw, (max-width: 1199px) 46vw, 280px';
		}
		if ( false !== strpos( $tag, 'loading="lazy"' ) ) {
			$sizes = 'auto, ' . $sizes;
		}
		return preg_replace( '/^<img\b/i', '<img srcset="' . esc_attr( $ss ) . '" sizes="' . $sizes . '"', $tag );
	}, $html );
}
}

// The cookie banner opens after the page has loaded, so its CSS need not hold up the first paint.
add_filter( 'style_loader_tag', function ( $tag, $handle ) {
	if ( 'ap3-cookie' !== $handle ) {
		return $tag;
	}
	return str_replace( " media='all'", " media='print' onload=\"this.media='all'\"", $tag );
}, 10, 2 );
