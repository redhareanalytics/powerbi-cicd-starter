set -e
python3 scripts/plant_model.py status "Plant Reliability" "Plant Reliability Live" "Plant Reliability Public"
python3 scripts/plant_model.py query "Plant Reliability" lab/q1.json
