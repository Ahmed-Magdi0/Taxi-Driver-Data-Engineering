{% macro timestamp_text(column_name) %}
    {{- return(adapter.dispatch('timestamp_text')(column_name)) -}}
{% endmacro %}

{% macro default__timestamp_text(column_name) %}
    to_char({{ column_name }}, 'YYYY-MM-DD HH24:MI:SS')
{%- endmacro %}

{% macro duckdb__timestamp_text(column_name) %}
    strftime({{ column_name }}, '%Y-%m-%d %H:%M:%S')
{%- endmacro %}
