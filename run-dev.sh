#!/usr/bin/env bash
# Run the ESG graph backend and frontend development servers.
set -euo pipefail

project_dir="/d/CurriculumArsAutomata/LeCour12112026/esg-graph"
backend_dir="${project_dir}/backend"
frontend_dir="${project_dir}/frontend"
python_exe="${backend_dir}/.venv/Scripts/python.exe"

PIDS=()
cleanup() {
  if [[ ${#PIDS[@]} -gt 0 ]]; then
    kill "${PIDS[@]}" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if [[ ! -d "${backend_dir}/.venv" ]]; then
  echo "Creating backend virtual environment..."
  python -m venv "${backend_dir}/.venv"
fi

echo "Installing backend dependencies..."
"${python_exe}" -m pip install --disable-pip-version-check -r "${backend_dir}/requirements.txt"

if [[ -d "${frontend_dir}/node_modules" ]]; then
  echo "Using existing frontend dependencies."
else
  echo "Installing frontend dependencies..."
  npm --prefix "${frontend_dir}" install
fi

cd "${backend_dir}"
echo "Applying backend migrations..."
"${python_exe}" manage.py migrate --noinput
echo "Seeding backend database..."
"${python_exe}" manage.py seed

echo "Starting Django backend on http://127.0.0.1:8000"
"${python_exe}" manage.py runserver "127.0.0.1:8000" --noreload &
PIDS+=("$!")

cd "${frontend_dir}"
echo "Starting Vite frontend on http://127.0.0.1:5173"
npm run dev &
PIDS+=("$!")

wait
