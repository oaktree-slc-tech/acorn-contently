// Guru Labs - CMS Base Classes and Helper Methods
// Copyright 2013 - Rob Oakes <roakes@gurulabs.com>
// All rights reserved
// Requirements - jQuery, Underscore.js, Backbone.js

// Helper methods

// var api_request = function(model, mupdates) {
//	var mdata = {'id' : model.get('id'), }
//	if (!_.isUndefined(mupdates)) mdata['updates'] = mupdates;
//	return mdata
// }

// var set_view = function(model, viewref) {
//	if (_.isUndefined(model.view)) model.view = viewref;
// }

// var remove_newlines = function(rstring) {
// 	return rstring.replace(/(\r\n|\n|\r)/gm,"")
// }

// var ContentModelBase = Backbone.Model.extend({
//	view : undefined,
//	requiredFields : function() { return [] },
//	setView : function(viewref) { set_view(this, viewref); },
//	saveModel : function() { this.save(); },
// });

// var PageContentModel = ContentModelBase.extend({
//	page: undefined,
//	setPage : function(pageref) {
//		if (!_.isUndefined(pageref)) this.page = pageref;
//	},
// });

var ContentViewBase = Backbone.View.extend({
	removeView : function(options) {
		options || (options = {});
		_.defaults(options, {
			afterFadeout : function() { },
		});
		var view = this;
		this.$el.fadeOut(function(){
			view.remove();
			if (_.isFunction(options.afterFadeout)) options.afterFadeout();
		});
	},
});