// Code Snippet 29 "A11y: hide form anti-spam field from screen readers" (front-end, active).
// Copy of the live snippet, kept here for reference.
// Accessibility (WCAG 4.1.2): hide the anti-spam "Website" field of every Bricks form from screen readers.
// The field is already moved off-screen and has tabindex="-1"; aria-hidden stops screen readers finding it.
add_filter( 'bricks/frontend/render_element', function ( $html, $element ) {
	if ( empty( $element->name ) || 'form' !== $element->name || false === strpos( $html, 'form-field-hpweb' ) ) {
		return $html;
	}
	return preg_replace(
		'/<div class="(form-group[^"]*)"([^>]*)>(?=\s*<label[^>]*>[^<]*<\/label>\s*<input[^>]*name="form-field-hpweb")/',
		'<div class="$1"$2 aria-hidden="true">',
		$html
	);
}, 10, 2 );
