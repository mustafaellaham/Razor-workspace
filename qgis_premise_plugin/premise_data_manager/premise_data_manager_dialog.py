# -*- coding: utf-8 -*-
"""
Premise Data Manager Dialog
============================
Split-layout dialog: Left = Auto fields + Product + Buttons
                     Right = User entry fields
"""

import csv
import os
import re
from math import floor

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QCheckBox, QGroupBox, QFileDialog, QMessageBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QProgressBar,
    QTextEdit, QGridLayout, QWidget, QScrollArea, QSizePolicy
)
from qgis.core import (
    QgsProject, QgsVectorLayer, QgsFeature, QgsSpatialIndex,
    QgsGeometry, QgsPointXY, QgsField
)
from qgis.gui import QgsMapLayerComboBox
from qgis.core import QgsMapLayerProxyModel
from qgis.PyQt.QtCore import QVariant

ENCODING = "23456789CFGHJMPQRVWX"


class PremiseDataManagerDialog(QDialog):

    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.setWindowTitle("Premise Data Manager")
        self.setMinimumWidth(900)
        self.setMinimumHeight(600)
        self.resize(1000, 700)
        
        self.product_type_map = {}
        self.setup_ui()
        self.populate_layers()
        self.connect_signals()

    def setup_ui(self):
        main_layout = QHBoxLayout()
        self.setLayout(main_layout)

        # ═══════════════════════════════════════════════════════════════
        # LEFT PANEL
        # ═══════════════════════════════════════════════════════════════
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_widget.setLayout(left_layout)
        left_widget.setMinimumWidth(420)

        # ── Layer Selection ──
        layer_group = QGroupBox("Layer Selection")
        layer_layout = QGridLayout()
        
        layer_layout.addWidget(QLabel("Premise Data Layer:"), 0, 0)
        self.premise_layer_combo = QgsMapLayerComboBox()
        self.premise_layer_combo.setFilters(QgsMapLayerProxyModel.VectorLayer)
        layer_layout.addWidget(self.premise_layer_combo, 0, 1)
        
        layer_layout.addWidget(QLabel("Aggregation Polygons:"), 1, 0)
        self.agg_layer_combo = QgsMapLayerComboBox()
        self.agg_layer_combo.setFilters(QgsMapLayerProxyModel.VectorLayer)
        layer_layout.addWidget(self.agg_layer_combo, 1, 1)
        
        layer_layout.addWidget(QLabel("Block Polygons:"), 2, 0)
        self.block_layer_combo = QgsMapLayerComboBox()
        self.block_layer_combo.setFilters(QgsMapLayerProxyModel.VectorLayer)
        layer_layout.addWidget(self.block_layer_combo, 2, 1)
        
        layer_group.setLayout(layer_layout)
        left_layout.addWidget(layer_group)

        # ── Auto-Filled Fields ──
        auto_group = QGroupBox("Auto-Filled (Plugin)")
        auto_layout = QGridLayout()
        
        auto_layout.addWidget(QLabel("Name:"), 0, 0)
        self.name_field = QLineEdit()
        self.name_field.setReadOnly(True)
        self.name_field.setPlaceholderText("Auto")
        auto_layout.addWidget(self.name_field, 0, 1)
        
        auto_layout.addWidget(QLabel("Aggregation:"), 1, 0)
        self.agg_field = QLineEdit()
        self.agg_field.setReadOnly(True)
        auto_layout.addWidget(self.agg_field, 1, 1)
        
        auto_layout.addWidget(QLabel("Block:"), 2, 0)
        self.block_field = QLineEdit()
        self.block_field.setReadOnly(True)
        auto_layout.addWidget(self.block_field, 2, 1)
        
        auto_layout.addWidget(QLabel("Geolocation:"), 3, 0)
        self.geo_field = QLineEdit()
        self.geo_field.setReadOnly(True)
        auto_layout.addWidget(self.geo_field, 3, 1)
        
        auto_layout.addWidget(QLabel("Latitude:"), 4, 0)
        self.lat_field = QLineEdit()
        self.lat_field.setReadOnly(True)
        auto_layout.addWidget(self.lat_field, 4, 1)
        
        auto_layout.addWidget(QLabel("Longitude:"), 5, 0)
        self.lon_field = QLineEdit()
        self.lon_field.setReadOnly(True)
        auto_layout.addWidget(self.lon_field, 5, 1)
        
        auto_layout.addWidget(QLabel("Plus Code:"), 6, 0)
        self.pluscode_field = QLineEdit()
        self.pluscode_field.setReadOnly(True)
        auto_layout.addWidget(self.pluscode_field, 6, 1)
        
        auto_layout.addWidget(QLabel("Plus Code Area:"), 7, 0)
        self.plusarea_field = QLineEdit()
        self.plusarea_field.setReadOnly(True)
        auto_layout.addWidget(self.plusarea_field, 7, 1)
        
        auto_group.setLayout(auto_layout)
        left_layout.addWidget(auto_group)

        # ── Product Type ──
        product_group = QGroupBox("Allowed Product Type")
        product_layout = QVBoxLayout()
        
        product_info = QLabel(
            "Default: Vuma Reach\n"
            "Upload file: PremiseName, ProductType\n"
            "Options: Vuma Reach | Vuma School | Vuma Church | Vuma Clinic"
        )
        product_info.setWordWrap(True)
        product_layout.addWidget(product_info)
        
        upload_layout = QHBoxLayout()
        self.product_file_path = QLineEdit()
        self.product_file_path.setPlaceholderText("No file (default: Vuma Reach)")
        self.product_file_path.setReadOnly(True)
        upload_layout.addWidget(self.product_file_path)
        
        self.btn_browse = QPushButton("Browse...")
        upload_layout.addWidget(self.btn_browse)
        product_layout.addLayout(upload_layout)
        
        self.product_preview = QTableWidget(0, 2)
        self.product_preview.setHorizontalHeaderLabels(["Premise Name", "Product Type"])
        self.product_preview.horizontalHeader().setStretchLastSection(True)
        self.product_preview.setMaximumHeight(100)
        product_layout.addWidget(self.product_preview)
        
        product_group.setLayout(product_layout)
        left_layout.addWidget(product_group)

        # ── Installation Type ──
        install_group = QGroupBox("Installation Type")
        install_layout = QHBoxLayout()
        self.install_type = QComboBox()
        self.install_type.setEditable(True)
        self.install_type.addItems(["Standard installation", "Aerial installation", "Underground installation"])
        install_layout.addWidget(self.install_type)
        install_group.setLayout(install_layout)
        left_layout.addWidget(install_group)

        # ── Log ──
        self.log_output = QTextEdit()
        self.log_output.setMaximumHeight(80)
        self.log_output.setPlaceholderText("Log output...")
        left_layout.addWidget(self.log_output)

        # ── Progress ──
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        left_layout.addWidget(self.progress)

        # ── Buttons ──
        btn_layout = QHBoxLayout()
        self.btn_preview = QPushButton("Preview Selected")
        self.btn_apply_selected = QPushButton("Apply to Selected")
        self.btn_apply_all = QPushButton("Apply to All")
        self.btn_close = QPushButton("Close")
        
        self.btn_preview.setMinimumHeight(30)
        self.btn_apply_selected.setMinimumHeight(30)
        self.btn_apply_all.setMinimumHeight(30)
        self.btn_close.setMinimumHeight(30)
        
        btn_layout.addWidget(self.btn_preview)
        btn_layout.addWidget(self.btn_apply_selected)
        btn_layout.addWidget(self.btn_apply_all)
        btn_layout.addWidget(self.btn_close)
        left_layout.addLayout(btn_layout)

        left_layout.addStretch()

        # ═══════════════════════════════════════════════════════════════
        # RIGHT PANEL (scrollable)
        # ═══════════════════════════════════════════════════════════════
        right_scroll = QScrollArea()
        right_scroll.setWidgetResizable(True)
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_widget.setLayout(right_layout)
        right_scroll.setWidget(right_widget)
        right_scroll.setMinimumWidth(400)

        # ── Geo Fields ──
        geo_group = QGroupBox("Geo Fields (User Entry)")
        geo_layout = QGridLayout()
        
        row = 0
        
        geo_layout.addWidget(QLabel("Street Number:"), row, 0)
        self.street_number = QLineEdit()
        self.street_number.setPlaceholderText("Enter street number")
        geo_layout.addWidget(self.street_number, row, 1)
        self.chk_street_num_na = QCheckBox("N/A (auto-fill)")
        geo_layout.addWidget(self.chk_street_num_na, row, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Street Name:"), row, 0)
        self.street_name = QLineEdit()
        self.street_name.setPlaceholderText("Enter street name")
        geo_layout.addWidget(self.street_name, row, 1)
        self.chk_street_name_na = QCheckBox("N/A (auto-fill)")
        geo_layout.addWidget(self.chk_street_name_na, row, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Suburb:"), row, 0)
        self.suburb = QLineEdit()
        self.suburb.setPlaceholderText("Enter suburb")
        geo_layout.addWidget(self.suburb, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Erf Number:"), row, 0)
        self.erf_number = QLineEdit()
        self.erf_number.setPlaceholderText("Enter erf number")
        geo_layout.addWidget(self.erf_number, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Postal Code:"), row, 0)
        self.postal_code = QLineEdit()
        self.postal_code.setPlaceholderText("Enter postal code")
        geo_layout.addWidget(self.postal_code, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("City:"), row, 0)
        self.city = QLineEdit()
        self.city.setPlaceholderText("Enter city")
        geo_layout.addWidget(self.city, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("District Municipality:"), row, 0)
        self.district_muni = QLineEdit()
        self.district_muni.setPlaceholderText("Enter district municipality")
        geo_layout.addWidget(self.district_muni, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Municipality:"), row, 0)
        self.municipality = QLineEdit()
        self.municipality.setPlaceholderText("Enter municipality")
        geo_layout.addWidget(self.municipality, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Province:"), row, 0)
        self.province = QLineEdit()
        self.province.setPlaceholderText("Enter province")
        geo_layout.addWidget(self.province, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Country:"), row, 0)
        self.country = QLineEdit()
        self.country.setPlaceholderText("South Africa")
        self.country.setText("South Africa")
        geo_layout.addWidget(self.country, row, 1, 1, 2)
        row += 1
        
        geo_layout.addWidget(QLabel("Status:"), row, 0)
        self.status = QComboBox()
        self.status.setEditable(True)
        self.status.addItems(["Pending", "Active", "Inactive", "Installed", "Surveyed"])
        geo_layout.addWidget(self.status, row, 1, 1, 2)
        
        geo_group.setLayout(geo_layout)
        right_layout.addWidget(geo_group)
        right_layout.addStretch()

        # Add panels to main
        main_layout.addWidget(left_widget, 1)
        main_layout.addWidget(right_scroll, 1)

    def connect_signals(self):
        """Connect button signals."""
        self.btn_browse.clicked.connect(self.browse_product_file)
        self.btn_preview.clicked.connect(self.preview_selected)
        self.btn_apply_selected.clicked.connect(lambda: self.apply_data(selected_only=True))
        self.btn_apply_all.clicked.connect(lambda: self.apply_data(selected_only=False))
        self.btn_close.clicked.connect(self.close)
        self.premise_layer_combo.layerChanged.connect(self.on_premise_layer_changed)

    def populate_layers(self):
        project = QgsProject.instance()
        for name in ["Premise data", "Premise", "premise_data", "Houses", "houses"]:
            layers = project.mapLayersByName(name)
            if layers:
                self.premise_layer_combo.setLayer(layers[0])
                break
        for name in ["Aggregation_polygons", "Aggregation"]:
            layers = project.mapLayersByName(name)
            if layers:
                self.agg_layer_combo.setLayer(layers[0])
                break
        for name in ["Block_polygons", "Block"]:
            layers = project.mapLayersByName(name)
            if layers:
                self.block_layer_combo.setLayer(layers[0])
                break

    def on_premise_layer_changed(self, layer):
        if layer and layer.selectedFeatureCount() > 0:
            self.preview_selected()

    def log(self, message):
        self.log_output.append(message)

    def browse_product_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Product Type File", "",
            "Text/CSV Files (*.txt *.csv);;All Files (*.*)"
        )
        if file_path:
            self.product_file_path.setText(file_path)
            self.load_product_file(file_path)

    def load_product_file(self, file_path):
        self.product_type_map.clear()
        self.product_preview.setRowCount(0)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                sample = f.read(1024)
                f.seek(0)
                delimiter = ','
                if '\t' in sample:
                    delimiter = '\t'
                reader = csv.reader(f, delimiter=delimiter)
                row_count = 0
                for row in reader:
                    if len(row) >= 2:
                        premise_name = row[0].strip()
                        product_type = row[1].strip()
                        self.product_type_map[premise_name] = product_type
                        self.product_preview.insertRow(row_count)
                        self.product_preview.setItem(row_count, 0, QTableWidgetItem(premise_name))
                        self.product_preview.setItem(row_count, 1, QTableWidgetItem(product_type))
                        row_count += 1
                self.log(f"Loaded {row_count} product type mappings")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load product file: {str(e)}")

    @staticmethod
    def normalize_longitude(lng):
        while lng < -180:
            lng += 360
        while lng >= 180:
            lng -= 360
        return lng

    def encode_olc(self, latitude, longitude, code_length=10):
        if code_length < 2 or (code_length < 10 and code_length % 2 != 0):
            code_length = 10
        lat = max(-90, min(90, latitude))
        lng = self.normalize_longitude(longitude)
        lat_val = int((lat + 90) * 8000)
        lng_val = int((lng + 180) * 8000)
        code = ''
        for i in range(10):
            if i % 2 == 0:
                digit = lat_val % 20
                lat_val = lat_val // 20
            else:
                digit = lng_val % 20
                lng_val = lng_val // 20
            code = ENCODING[digit] + code
        code = code[:8] + '+' + code[8:]
        return code

    def get_plus_code_area(self, full_code):
        return full_code[:4]

    def get_containing_polygon_value(self, point_geom, polygon_layer, attribute_name='name'):
        if not polygon_layer or not point_geom:
            return None
        spatial_index = QgsSpatialIndex(polygon_layer.getFeatures())
        candidate_ids = spatial_index.intersects(point_geom.boundingBox())
        for fid in candidate_ids:
            candidate = polygon_layer.getFeature(fid)
            if candidate.geometry().contains(point_geom):
                return candidate.attribute(attribute_name)
        return None

    def preview_selected(self):
        layer = self.premise_layer_combo.currentLayer()
        if not layer:
            QMessageBox.warning(self, "Error", "Please select a Premise Data layer.")
            return
        selected = layer.selectedFeatures()
        if not selected:
            QMessageBox.information(self, "Info", "No features selected. Select a premise first.")
            return
        feature = selected[0]
        geom = feature.geometry()
        name = feature.attribute('name') or feature.attribute('Name') or f"Premise_{feature.id()}"
        self.name_field.setText(str(name))
        agg_layer = self.agg_layer_combo.currentLayer()
        agg_val = self.get_containing_polygon_value(geom, agg_layer, 'ID')
        if agg_val is None:
            agg_val = self.get_containing_polygon_value(geom, agg_layer, 'name')
        self.agg_field.setText(str(agg_val) if agg_val else "Not found")
        block_layer = self.block_layer_combo.currentLayer()
        block_val = self.get_containing_polygon_value(geom, block_layer, 'name')
        if block_val is None:
            block_val = self.get_containing_polygon_value(geom, block_layer, 'ID')
        self.block_field.setText(str(block_val) if block_val else "Not found")
        point = geom.asPoint()
        lat, lon = point.y(), point.x()
        self.lat_field.setText(str(lat))
        self.lon_field.setText(str(lon))
        self.geo_field.setText(f"{lat}, {lon}")
        plus_code = self.encode_olc(lat, lon)
        self.pluscode_field.setText(plus_code)
        self.plusarea_field.setText(self.get_plus_code_area(plus_code))
        if name in self.product_type_map:
            self.log(f"Product type for '{name}': {self.product_type_map[name]}")
        self.log(f"Previewed: {name}")

    def ensure_fields_exist(self, layer):
        field_definitions = [
            ("Name", QVariant.String, 100),
            ("Aggregation", QVariant.String, 100),
            ("Block", QVariant.String, 100),
            ("Allowed_Product_Type", QVariant.String, 50),
            ("Installation_Type", QVariant.String, 50),
            ("Geo_Street_Number", QVariant.String, 50),
            ("Geo_Street_Name", QVariant.String, 100),
            ("Geo_Suburb", QVariant.String, 100),
            ("Geo_Erf_Number", QVariant.String, 50),
            ("Geolocation", QVariant.String, 50),
            ("Latitude", QVariant.Double, 0),
            ("Longitude", QVariant.Double, 0),
            ("Geo_Postal_Code", QVariant.String, 20),
            ("City", QVariant.String, 100),
            ("Geo_District_Municipality", QVariant.String, 100),
            ("Geo_Municipality", QVariant.String, 100),
            ("Geo_Province", QVariant.String, 100),
            ("Country", QVariant.String, 100),
            ("Status", QVariant.String, 50),
            ("Google_Plus_Code_Area", QVariant.String, 10),
            ("Google_Plus_Code", QVariant.String, 20),
        ]
        provider = layer.dataProvider()
        existing_names = [f.name() for f in provider.fields()]
        fields_to_add = []
        for name, qtype, length in field_definitions:
            if name not in existing_names and name.replace('_', ' ') not in existing_names:
                if qtype == QVariant.Double:
                    fields_to_add.append(QgsField(name, qtype, len=0, prec=8))
                else:
                    fields_to_add.append(QgsField(name, qtype, len=length))
        if fields_to_add:
            provider.addAttributes(fields_to_add)
            layer.updateFields()
            self.log(f"Added {len(fields_to_add)} missing fields")
        return [f.name() for f in provider.fields()]

    def apply_data(self, selected_only=False):
        layer = self.premise_layer_combo.currentLayer()
        if not layer:
            QMessageBox.warning(self, "Error", "Please select a Premise Data layer.")
            return
        agg_layer = self.agg_layer_combo.currentLayer()
        block_layer = self.block_layer_combo.currentLayer()
        existing_names = self.ensure_fields_exist(layer)
        
        if selected_only:
            features = layer.selectedFeatures()
            if not features:
                QMessageBox.information(self, "Info", "No features selected.")
                return
        else:
            features = list(layer.getFeatures())
        
        total = len(features)
        self.progress.setVisible(True)
        self.progress.setMaximum(total)
        self.progress.setValue(0)
        
        layer.startEditing()
        try:
            for i, feature in enumerate(features):
                self.progress.setValue(i + 1)
                fid = feature.id()
                geom = feature.geometry()
                if not geom or geom.isEmpty():
                    continue
                point = geom.asPoint()
                lat, lon = point.y(), point.x()
                name = feature.attribute('name') or feature.attribute('Name') or f"Premise_{fid}"
                self.set_attr(layer, fid, existing_names, 'Name', str(name))
                agg_val = self.get_containing_polygon_value(geom, agg_layer, 'ID')
                if agg_val is None:
                    agg_val = self.get_containing_polygon_value(geom, agg_layer, 'name')
                self.set_attr(layer, fid, existing_names, 'Aggregation', str(agg_val) if agg_val else None)
                block_val = self.get_containing_polygon_value(geom, block_layer, 'name')
                if block_val is None:
                    block_val = self.get_containing_polygon_value(geom, block_layer, 'ID')
                self.set_attr(layer, fid, existing_names, 'Block', str(block_val) if block_val else None)
                product_type = self.product_type_map.get(str(name), "Vuma Reach")
                self.set_attr(layer, fid, existing_names, 'Allowed_Product_Type', product_type)
                install = self.install_type.currentText() or "Standard installation"
                self.set_attr(layer, fid, existing_names, 'Installation_Type', install)
                if self.chk_street_num_na.isChecked():
                    street_num = "N/A"
                else:
                    street_num = self.street_number.text() or ""
                self.set_attr(layer, fid, existing_names, 'Geo_Street_Number', street_num)
                if self.chk_street_name_na.isChecked():
                    street_name = "N/A"
                else:
                    street_name = self.street_name.text() or ""
                self.set_attr(layer, fid, existing_names, 'Geo_Street_Name', street_name)
                self.set_attr(layer, fid, existing_names, 'Geo_Suburb', self.suburb.text())
                self.set_attr(layer, fid, existing_names, 'Geo_Erf_Number', self.erf_number.text())
                self.set_attr(layer, fid, existing_names, 'Geolocation', f"{lat}, {lon}")
                self.set_attr(layer, fid, existing_names, 'Latitude', lat)
                self.set_attr(layer, fid, existing_names, 'Longitude', lon)
                self.set_attr(layer, fid, existing_names, 'Geo_Postal_Code', self.postal_code.text())
                self.set_attr(layer, fid, existing_names, 'City', self.city.text())
                self.set_attr(layer, fid, existing_names, 'Geo_District_Municipality', self.district_muni.text())
                self.set_attr(layer, fid, existing_names, 'Geo_Municipality', self.municipality.text())
                self.set_attr(layer, fid, existing_names, 'Geo_Province', self.province.text())
                self.set_attr(layer, fid, existing_names, 'Country', self.country.text() or "South Africa")
                self.set_attr(layer, fid, existing_names, 'Status', self.status.currentText())
                plus_code = self.encode_olc(lat, lon)
                self.set_attr(layer, fid, existing_names, 'Google_Plus_Code', plus_code)
                self.set_attr(layer, fid, existing_names, 'Google_Plus_Code_Area', self.get_plus_code_area(plus_code))
            
            if layer.commitChanges():
                self.log(f"Successfully updated {total} premise records.")
                QMessageBox.information(self, "Success", f"Updated {total} premise records.")
            else:
                self.log("ERROR: Failed to commit changes.")
                QMessageBox.critical(self, "Error", "Failed to save changes.")
        except Exception as e:
            layer.rollBack()
            self.log(f"ERROR: {str(e)}")
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")
        finally:
            self.progress.setVisible(False)

    def set_attr(self, layer, fid, existing_names, field_name, value):
        if value is None:
            return
        idx = layer.fields().indexOf(field_name)
        if idx == -1:
            idx = layer.fields().indexOf(field_name.replace('_', ' '))
        if idx == -1:
            return
        layer.changeAttributeValue(fid, idx, value)
