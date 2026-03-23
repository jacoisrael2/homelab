#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# rename-to-finlog.sh
# Substitui TODAS as referências de finlog → finlog no projeto
# Uso: bash rename-to-finlog.sh /caminho/do/projeto
# ─────────────────────────────────────────────────────────────────────────────

set -e

PROJECT_DIR="${1:-.}"
cd "$PROJECT_DIR"

echo "======================================================"
echo "  FinLog → FinLog  |  Rename Script"
echo "  Diretório: $(pwd)"
echo "======================================================"
echo ""

# ─── 1. Substituição em CONTEÚDO dos arquivos ──────────────────────────────
echo "▶ [1/4] Substituindo conteúdo dos arquivos..."

# Extensões de texto a processar
EXTENSIONS=(
  "*.py" "*.ts" "*.tsx" "*.js" "*.jsx" "*.json"
  "*.yaml" "*.yml" "*.md" "*.txt" "*.env" "*.example"
  "*.html" "*.css" "*.conf" "*.sh" "*.toml" "*.cfg"
  "Dockerfile" "*.dockerfile"
)

for EXT in "${EXTENSIONS[@]}"; do
  find . \
    -not -path "./.git/*" \
    -not -path "./node_modules/*" \
    -not -path "./.venv/*" \
    -name "$EXT" \
    -type f | while read -r FILE; do

    # Variações case-sensitive
    sed -i \
      -e 's/FinLog/FinLog/g' \
      -e 's/finlog/finlog/g' \
      -e 's/FINLOG/FINLOG/g' \
      -e 's/finlog/finlog/g' \
      -e 's/finlog/finlog/g' \
      "$FILE"
  done
done

echo "   ✅ Conteúdo substituído"

# ─── 2. Renomear ARQUIVOS com finlog no nome ────────────────────────────
echo ""
echo "▶ [2/4] Renomeando arquivos com 'finlog' no nome..."

find . \
  -not -path "./.git/*" \
  -not -path "./node_modules/*" \
  -type f \
  -iname "*finlog*" | while read -r FILE; do
  NEWFILE=$(echo "$FILE" | sed -e 's/finlog/finlog/gi' -e 's/FinLog/FinLog/g')
  if [ "$FILE" != "$NEWFILE" ]; then
    mv "$FILE" "$NEWFILE"
    echo "   ✏️  $FILE → $NEWFILE"
  fi
done

echo "   ✅ Arquivos renomeados"

# ─── 3. Renomear PASTAS com finlog no nome ──────────────────────────────
echo ""
echo "▶ [3/4] Renomeando pastas com 'finlog' no nome..."

# Processar do mais profundo para o mais raso (evita conflito de path)
find . \
  -not -path "./.git/*" \
  -type d \
  -iname "*finlog*" | sort -r | while read -r DIR; do
  NEWDIR=$(echo "$DIR" | sed -e 's/finlog/finlog/gi' -e 's/FinLog/FinLog/g')
  if [ "$DIR" != "$NEWDIR" ]; then
    mv "$DIR" "$NEWDIR"
    echo "   📁  $DIR → $NEWDIR"
  fi
done

echo "   ✅ Pastas renomeadas"

# ─── 4. Verificação final ───────────────────────────────────────────────────
echo ""
echo "▶ [4/4] Verificando se ainda existem referências..."

REMAINING=$(grep -rl "finlog\|FinLog\|FINLOG" \
  --include="*.py" --include="*.ts" --include="*.tsx" \
  --include="*.yaml" --include="*.yml" --include="*.json" \
  --include="*.md" --include="*.sh" --include="*.conf" \
  --include="*.html" --include="*.css" --include="*.env" \
  --include="Dockerfile" \
  --exclude-dir=".git" \
  --exclude-dir="node_modules" \
  . 2>/dev/null || true)

if [ -z "$REMAINING" ]; then
  echo "   ✅ Nenhuma referência restante. Tudo limpo!"
else
  echo "   ⚠️  Ainda encontradas referências em:"
  echo "$REMAINING" | sed 's/^/      - /'
fi

echo ""
echo "======================================================"
echo "  ✅  CONCLUÍDO — Projeto renomeado para FinLog"
echo "======================================================"
echo ""
echo "Próximos passos:"
echo "  1. cd $PROJECT_DIR"
echo "  2. git add ."
echo '  3. git commit -m "chore: rename finlog → finlog"'
echo "  4. git push"
