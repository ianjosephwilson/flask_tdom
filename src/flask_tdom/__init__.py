import typing as t
from contextvars import ContextVar

from string.templatelib import Template
from tdom import html
from tdom.processor import ProcessContext
from flask.globals import app_ctx
from flask.ctx import AppContext
from flask.helpers import stream_with_context
from flask.signals import before_render_template
from flask.signals import template_rendered
from jinja2 import Template


def render_template(t: Template, **context: t.Any) -> str:
    ctx = app_ctx._get_current_object()
    return _render(ctx, t, context)


FlaskCtx: ContextVar[dict[str, t.Any]] = ContextVar('FlaskCtx', default=None)


_default_process_ctx = ProcessContext()


def _render(ctx: AppContext, template: Template, context: dict[str, t.Any]) -> str:
    app = ctx.app
    app.update_template_context(context)
    before_render_template.send(
        app, _async_wrapper=app.ensure_sync, template=template, context=context
    )
    # Set context for template
    with FlaskCtx.set(context):
        rv = html(template, assume_ctx=_default_process_ctx)
    template_rendered.send(
        app, _async_wrapper=app.ensure_sync, template=template, context=context
    )
    return rv
