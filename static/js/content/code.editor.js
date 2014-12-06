// Guru Labs - Code Editor
// Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// All Rights Reserved
// Requirements - Underscore.js, jQuery, Backbone.js, GuruLabs Base, ACE
var Content = Content || _.clone(GuruLabs.namespace_structure);
Content.ACE = Content.ACE || {};

// Code Editor API Codes and Options
Content.ACE.modes = {
	html: 'ace/mode/html',
	javascript: 'ace/mode/javascript',
	python: 'ace/mode/python',
}

Content.ACE.themes = {
	monokai: 'ace/theme/monokai',
	xcode: 'ace/theme/xcode',
	github: 'ace/theme/github',
}


// Code Editor Models

Content.Models.SourceCodeModel = GuruLabs.Models.BaseModel.extend({
	// Base model for Guru Labs code
	defaults: {
		'title' : '',
		parent: null,
		url_stub: '',
	},

	initialize: function(attributes, options) {
		options = options || {};
		GuruLabs.Models.BaseModel.prototype.initialize.apply(this, [attributes, options]);
	}

});


// Code Editor Manager
Content.Views.CodeEditorManager = GuruLabs.Views.BaseView.extend({
	// CodeEditorManager: Used to initialize code editor views

	//	@option init_code_fields (bool, default=true): Controls whether initView should
	//		be called as part of the view initialization
	//	@option form_loaddata (bool, default=true): Controls whether data should be added to the 
	//		model from the view as part of initialization. When true, the toggle switch value will
	//		be added to the model attributes as part of initialization. (Passed to child views.)
	//	@option form_trackchanges (bool, default=true): Controls whether the view should track
	//		changes to the underlying HTML widget. When true, when the onchange event of child views
	//		fires, the model attribute will be updated. (Passed to child views.)

	//	@signal 'code:editor:view:init' fieldname (str), code editor view (Content.Views.CodeEditor):
	//		Triggered when a code editor view is initialized.

	init_code_fields: true,
	form_loaddata: true,
	form_trackchanges: true,

	code_fieldnames: [],

	initialize: function(options) {
		options = options || {};
		var mview = this;

		// View options
		_.defaults(options, _.extend({},
			_.pick(this, 'init_code_fields', 'form_loaddata', 'form_trackchanges', 'code_fieldnames')));
		this.init_code_fields = options.init_code_fields;
		this.form_loaddata = options.form_loaddata;
		this.form_trackchanges = options.form_trackchanges;
		this.code_fieldnames = options.code_fieldnames;
	},

	initView: function() {
		// Initialize UI references and code editor fields
		_.each(this.code_fieldnames, this.initCodeEditor.bind(this));
	},

	initCodeEditor: function(fieldname) {
		var code_editor_view;
		throw new Error('Implement code manager init logic for code editors');
		this.trigger('code:editor:view:init', fieldname, code_editor_view);
	}

});



// Code Editor

Content.Views.CodeEditor = GuruLabs.Views.BaseModelView.extend({
	// Code editor (using the ACE JavaScript text editor) suitable for simple source code models.

	//	@option init_editor (default=true): Create the editor at the same time that the
	//		view is initialized

	//	@option fieldname (default='content'): Field name to be used for the code editor content
	//	@option maxlines (integer): Maximum number of lines to show 
	//		in the editor without scrolling. If undefined, no value is set within the editor
	
	//	@option mode (string, valid=['html', 'javascript', 'python']):
	//		String value which describes what mode the editor should be set to. Defines behavior
	//		such as autocomplete, and syntax highlighting.
	//	@option theme (string, default='github', valid=['monokai', 'xcode', 'github']):
	//		Theme which should be used for syntax highlighting

	init_editor: true,

	editor: undefined,		// Internal reference to ACE editor object
	$editor: undefined,		// Internal jQuery reference to editor element
	session: undefined,		// Internal reference to editor session
	document: undefined,	// Internal reference to model document
	
	fieldname: 'content',

	editor_classname: 'code-edit',

	maxlines: undefined,
	mode: undefined,
	theme: 'github',

	initialize: function(options) {
		options = options || {};

		// View options
		_.defaults(options, {
			init_editor: this.init_editor,
			fieldname: this.fieldname,
			editor_classname: this.editor_classname,
		});
		this.init_editor = options.init_editor;
		this.fieldname = options.fieldname;
		this.editor_classname = options.editor_classname;
		this.maxlines = options.maxlines;
		this.mode = options.mode;

		// Initialize editor and events
		if (this.init_editor) this.initView();
		this.listenTo(this.model, 'destroy', this.removeView.bind(this));
	},

	initView: function() {
		// Initialize view and UI references
		var ceditor = this;
		if (this.$el.hasClass(this.editor_classname)) this.$editor = this.$el;
		else this.$editor = this.$('.'+this.editor_classname);
		if (this.$editor.length > 0) this.$editor.each(function(){
			var control = $(this);
			ceditor.initCodeEditor(control[0]);
		});

	},

	initCodeEditor: function(element) {
		// 	Initialize code editor
		//	@input celement (DOM element reference): The element used to initialize the editor.
		//		The element should be a div (or another HTML5 semantic element) with a unique ID
		var ceditor_view = this;
		this.editor = ace.edit(element);
		if (_.isUndefined(this.session)) this.session = this.editor.getSession();
		if (_.isUndefined(this.document)) this.document = this.session.getDocument();
		
		// Set editor options
		if (!_.isUndefined(this.maxlines)) this.editor.setOption('maxLines', 40); // Max number of lines
		// Editor Mode
		if (!_.isUndefined(this.mode)) {
			if (_.has(Content.ACE.modes, this.mode))
				this.editor.getSession().setMode(Content.ACE.modes[this.mode]);
			else throw new Error(
				'initCodeEditor: Unable to set editor mode, does not exist: ' + this.mode);
		}
		// Editor theme
		if (_.has(Content.ACE.themes, this.theme))
			this.editor.setTheme(Content.ACE.themes[this.theme])
		else throw new Error(
			'initCodeEditor: Unable to set editor theme, does not exist: ' + this.theme);

		// Add editor content to model
		this.model.attributes[this.fieldname] = this.document.getAllLines().join('\n');
		this.listenTo(this.model, 'save:prep', function(){
			ceditor_view.model.set(
				ceditor_view.fieldname, ceditor_view.document.getAllLines().join('\n'));
		});
		
		// Initialize editor events
		this.document.on('change', function(event) { ceditor_view.model.trigger('change'); })
	},

});