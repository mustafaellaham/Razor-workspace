# Premise Data Manager

QGIS plugin for managing premise data in FTTH network design projects.

## Features

### Auto-Filled Fields (Plugin)
- **Name** — Extracted from feature name
- **Aggregation** — Spatial join with `Aggregation_polygons` layer
- **Block** — Spatial join with `Block_polygons` layer
- **Geolocation** — Auto-generated from point coordinates
- **Latitude** — From `$y` coordinate
- **Longitude** — From `$x` coordinate
- **Google Plus Code** — Open Location Code (OLC) calculated from lat/lng
- **Google Plus Code Area** — First 4 characters of the full Plus Code

### Product Type Upload
- Upload a `.txt` or `.csv` file with: `PremiseName, ProductType`
- Supported product types: `Vuma Reach`, `Vuma School`, `Vuma Church`, `Vuma Clinic`
- Default when no file or no match: `Vuma Reach`

### Installation Type
- Default: `Standard installation`
- User can override or add custom types

### Geo Fields
- **Street Number** — User entry, or auto-fill "N/A" if checkbox ticked
- **Street Name** — User entry, or auto-fill "N/A" if checkbox ticked
- **Suburb** — User entry
- **Erf Number** — User entry
- **Postal Code** — User entry
- **City** — User entry
- **District Municipality** — User entry
- **Municipality** — User entry
- **Province** — User entry
- **Country** — Default: `South Africa`
- **Status** — Dropdown: Pending, Active, Inactive, Installed, Surveyed

## Installation

1. Download `premise_data_manager.zip`
2. In QGIS: `Plugins → Manage and Install Plugins → Install from ZIP`
3. Select the downloaded ZIP file
4. The plugin appears in the toolbar as "Premise Data Manager"

## Usage

1. Open the plugin from the toolbar
2. Select your **Premise Data** layer, **Aggregation Polygons**, and **Block Polygons**
3. (Optional) Upload a product type text file
4. Fill in the user fields (Suburb, City, Status, etc.)
5. Use checkboxes for Street Number/Name "Not Available"
6. Click **Preview Selected** to see what will be filled
7. Click **Apply to Selected** or **Apply to All**

## Product Type File Format

```csv
PremiseName1,Vuma School
PremiseName2,Vuma Reach
PremiseName3,Vuma Church
```

Or tab-separated:
```
PremiseName1	Vuma School
PremiseName2	Vuma Reach
```

## Google Plus Code

Uses the Open Location Code (OLC) algorithm — no internet required. Encodes lat/lng into a short code like `7G2F9G8F+9W`.

## Author

Mustafa M M Elaham
