$(document).ready(function(){
	// Find all redactor editor widgets
	$('.redactor-edit').each(function(){
		var $control = $(this);
		// Modify the label tag so that it is visible after redactor initializes
		$label = $('label[for="'+$control.attr('id')+'"]');
		$label.replaceWith(function(){
			return $('<h3/>', {
				class: 'redactor-label',
				html: this.innerHTML,
			});
		});
		// Initialize redactor
		$control.redactor();
	});
});