import sys
import subprocess
import os

def run_script(script_name):
    print(f"\n=========================================")
    print(f"Running script: {script_name}")
    print(f"=========================================")
    result = subprocess.run([sys.executable, script_name], capture_output=False, text=True)
    if result.returncode != 0:
        print(f"Error executing {script_name}. Pipeline aborted.")
        sys.exit(result.returncode)
    print(f"Finished script: {script_name} successfully.")

def main():
    # Paths to the scripts
    cleaning_script = os.path.join("src", "data_cleaning.py")
    feature_script = os.path.join("src", "feature_engineering.py")
    tableau_script = os.path.join("src", "generate_tableau.py")
    
    # Run in sequence
    run_script(cleaning_script)
    run_script(feature_script)
    run_script(tableau_script)
    
    print("\n=========================================")
    print("COVID-19 DATA PIPELINE COMPLETED SUCCESSFULLY!")
    print("All processed data and dashboards are updated.")
    print("=========================================")

if __name__ == "__main__":
    main()
