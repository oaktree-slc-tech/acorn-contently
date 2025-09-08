// Django Admin Code Editor Helpers
// Copyright 2018 - 2025. Rob Oakes <rob.oakes@oak-tree.us>.
// All Rights Reserved.

// Requirements - Underscore.js, jQuery, Backbone.js, Guru Labs Base, ACE, Content Code Editor
var Content = Content || _.clone(GuruLabs.namespace_structure, { deep: true });
Content.ACE = Content.ACE || {};
Content.DjangoAdmin = Content.DjangoAdmin || _.clone(GuruLabs.namespace_structure, { deep: true });


// The Code Editor in Django Admin works by initializing an instance of ACE when provided with a fieldname.
// Alongside the editor instance, a handler is initialized that copies the editor buffer to a hidden
// field prior to form submission.


Content.DjangoAdmin.initCodeEditor = function(model_fieldname, selector, options) {
	// Initialize a Code editor using the provided model fieldname, selector, and options
	
	// @returns object with editor, session, and doc
	options = options || {};

	_.defaults(options, Content.ACE.defaults, {
		code_language_attr: Content.ACE.code_language_attr,
		hidden_selector: 'input[name='+model_fieldname+']',
	});


	// Retrieve editor control and options
	var $control = $(selector);
	if (!$control.length) 
		throw new Error('Invalid selector string, unable to find element with selector ' + selector);

	// Retrieve reference to the hidden input which will store the values for submission
	var $hidden = $control.siblings('input[name='+model_fieldname+']');
	if (!$hidden.length)
		throw new Error('Invalid model fieldname, unable to find hidden input control for form submission');

	// Add default options from editor instance
	_.defaults(options, { mode: $control.attr(options.code_language_attr) });

	// Initialize ACE editor, session, and document
	var editor = ace.edit($control[0]);
	var session = editor.getSession();
	var doc = session.getDocument();

	// Initialize editor options, mode, and theme
	editor.setOptions({ maxLines: options.maxlines });

	if (options.mode && _.has(Content.ACE.modes, options.mode))
		session.setMode(Content.ACE.modes[options.mode]);
	if (options.theme && _.has(Content.ACE.themes, options.theme))
		editor.setTheme(Content.ACE.themes[options.theme]);

	// Copy contents of document buffer to input control for saving to Wagtail
	$hidden.closest('form').submit(function(){
		$hidden.val(editor.getValue());
	});

	return { editor: editor, session: session, document: doc }
}

