import typing as t
from contextvars import ContextVar
from string.templatelib import Template
from types import MappingProxyType

from flask.globals import app_ctx
from flask.ctx import AppContext
from flask.signals import before_render_template
from flask.signals import template_rendered

from tdom import html
from tdom.processor import ProcessContext


def render_template(t: Template, **context: t.Any) -> str:
    ctx = app_ctx._get_current_object()  # pyright: ignore
    return _render(ctx, t, context)


FlaskCtx: ContextVar[MappingProxyType[str, t.Any]] = ContextVar(
    "FlaskCtx", default=MappingProxyType({})
)


_default_process_ctx = ProcessContext()


def _render(ctx: AppContext, template: Template, context: dict[str, t.Any]) -> str:
    app = ctx.app
    app.update_template_context(context)
    before_render_template.send(
        app, _async_wrapper=app.ensure_sync, template=template, context=context
    )
    # Set context for template
    with FlaskCtx.set(MappingProxyType(context)):
        rv = html(template, assume_ctx=_default_process_ctx)
    template_rendered.send(
        app, _async_wrapper=app.ensure_sync, template=template, context=context
    )
    return rv
