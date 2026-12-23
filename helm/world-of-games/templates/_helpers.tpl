{{- define "wog.name" -}}
world-of-games
{{- end -}}

{{- define "wog.labels" -}}
app.kubernetes.io/name: {{ include "wog.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{- define "wog.mysqlHost" -}}
{{ .Release.Name }}-mysql
{{- end -}}
