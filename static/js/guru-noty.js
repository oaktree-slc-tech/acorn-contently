
function setupNoty(options) {
	options || (options = {});
	_.defaults(options, {
		layout: 'bottom', 
		theme: 'guruLabsTheme',
		type: 'alert',
		dismissQueue: true, // If you want to use queue feature set this true
		template: '<div class="noty_message"><span class="noty_text"></span><div class="noty_close"></div></div>',
		callback: {
			onShow: function() {},
			afterShow: function() {},
			onClose: function() {},
			afterClose: function() {},
		},
		animation: {
			open: {height: 'toggle'},
			close: {height: 'toggle'},
			easing: 'swing',
			speed: 500 // opening & closing animation speed
		},
		timeout: false,
		force: true,
		modal: false,
		closeWith: ['click'],
		buttons: false,
	});
	// Setup Noty Default Options
	$.noty.defaults = options;
}