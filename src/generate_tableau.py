import os
import zipfile
import shutil

TWB_CONTENT = """<?xml version='1.0' encoding='utf-8' ?>
<workbook source-build='2023.1.0' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <document-format-change-manifest>
    <AutoCreateAndUpdateDse />
    <MapboxVectorTileAndLayers />
    <SchemaViewerObjectModel />
    <SheetIdentifierTracking />
    <WindowsPersistSimpleAndZoneLayout />
  </document-format-change-manifest>
  <connection-list class='federated'>
    <connection class='textscan' directory='Data' filename='covid_processed.csv' separator=',' />
  </connection-list>
  <datasources>
    <datasource caption='COVID-19 Processed Data' name='covid_processed'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption='covid_processed' name='covid_processed_conn'>
            <connection class='textscan' directory='Data' filename='covid_processed.csv' separator=',' />
          </named-connection>
        </named-connections>
      </connection>
    </datasource>
  </datasources>
  <worksheets>
    <worksheet name='Executive Summary'>
      <table>
        <view>
          <datasources />
          <aggregation value='true' />
        </view>
      </table>
    </worksheet>
    <worksheet name='Global Trend Analysis'>
      <table>
        <view>
          <datasources />
          <aggregation value='true' />
        </view>
      </table>
    </worksheet>
    <worksheet name='Vaccination Analysis'>
      <table>
        <view>
          <datasources />
          <aggregation value='true' />
        </view>
      </table>
    </worksheet>
    <worksheet name='Country Comparison'>
      <table>
        <view>
          <datasources />
          <aggregation value='true' />
        </view>
      </table>
    </worksheet>
  </worksheets>
  <dashboards>
    <dashboard name='COVID-19 Global Dashboard'>
      <style />
      <zones>
        <zone id='1' name='Executive Summary' type-button='share' />
      </zones>
    </dashboard>
  </dashboards>
  <windows>
    <window class='dashboard' name='COVID-19 Global Dashboard' />
  </windows>
</workbook>
"""

def generate_tableau_packaged_workbook():
    processed_csv = os.path.join("data", "processed", "covid_processed.csv")
    if not os.path.exists(processed_csv):
        raise FileNotFoundError(f"Processed CSV not found at {processed_csv}. Run the ingestion pipeline first.")
        
    dashboard_dir = "dashboard"
    os.makedirs(dashboard_dir, exist_ok=True)
    twbx_path = os.path.join(dashboard_dir, "tableau_dashboard.twbx")
    
    # We will create a temporary twb file and package it
    temp_twb = "tableau_dashboard.twb"
    with open(temp_twb, "w", encoding="utf-8") as f:
        f.write(TWB_CONTENT)
        
    print(f"Creating Tableau packaged workbook at {twbx_path}...")
    with zipfile.ZipFile(twbx_path, 'w', zipfile.ZIP_DEFLATED) as twbx:
        # Add the workbook XML as the root
        twbx.write(temp_twb, arcname="tableau_dashboard.twb")
        # Add the data file under the 'Data/' folder in the package
        twbx.write(processed_csv, arcname=os.path.join("Data", "covid_processed.csv"))
        
    # Clean up the temporary twb file
    if os.path.exists(temp_twb):
        os.remove(temp_twb)
        
    print("Tableau packaged workbook (.twbx) created successfully!")

if __name__ == "__main__":
    generate_tableau_packaged_workbook()
