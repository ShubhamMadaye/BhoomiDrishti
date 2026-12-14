import React, { useState, useEffect, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  MapPin,
  Filter,
  Layers,
  Shield,
  ExternalLink,
  Activity,
  AlertTriangle,
  X,
} from 'lucide-react';
import { gisApi } from '../services/api';
import { GISCollection, GISFeature } from '../types';
import { RiskBadge } from '../components/RiskBadge';
import L from 'leaflet';

export const GIS: React.FC = () => {
  const navigate = useNavigate();
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersLayerRef = useRef<L.LayerGroup | null>(null);

  const [stateFilter, setStateFilter] = useState('');
  const [riskFilter, setRiskFilter] = useState('');
  const [geoData, setGeoData] = useState<GISCollection | null>(null);
  const [selectedFeature, setSelectedFeature] = useState<GISFeature | null>(null);
  const [loading, setLoading] = useState(true);

  // Initialize Map
  useEffect(() => {
    if (!mapContainerRef.current || mapInstanceRef.current) return;

    // Default center around central India (approx 20.5937° N, 78.9629° E)
    const map = L.map(mapContainerRef.current, {
      center: [19.7515, 75.7139],
      zoom: 6,
      zoomControl: true,
    });

    // Dark Positron CartoDB tiles
    // CARTO Dark Matter basemap
    const CARTO_API_KEY = import.meta.env.VITE_CARTO_API_KEY;

    L.tileLayer(
      `https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png?key=${CARTO_API_KEY}`,
      {
        attribution:
          '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
        subdomains: 'abcd',
        maxZoom: 19,
      }
    ).addTo(map);

    const markersLayer = L.layerGroup().addTo(map);
    markersLayerRef.current = markersLayer;
    mapInstanceRef.current = map;

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  // Fetch GeoJSON data
  const fetchGISData = async () => {
    try {
      setLoading(true);
      const data = await gisApi.getProjectsGeoJSON({
        state: stateFilter || undefined,
        risk_category: riskFilter || undefined,
      });
      setGeoData(data);
    } catch (err) {
      console.error('Failed to load GIS GeoJSON:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGISData();
  }, [stateFilter, riskFilter]);

  // Update map markers when data changes
  useEffect(() => {
    if (!mapInstanceRef.current || !markersLayerRef.current || !geoData) return;

    markersLayerRef.current.clearLayers();

    const bounds: L.LatLngTuple[] = [];

    geoData.features.forEach((feature) => {
      const [lng, lat] = feature.geometry.coordinates;
      if (!lat || !lng) return;

      bounds.push([lat, lng]);

      const cat = feature.properties.risk_category || 'UNASSESSED';
      let pinColor = '#94a3b8';
      if (cat === 'HIGH') pinColor = '#ef4444';
      if (cat === 'MEDIUM') pinColor = '#f59e0b';
      if (cat === 'LOW') pinColor = '#10b981';

      // Custom pulsing SVG marker icon
      const customIcon = L.divIcon({
        className: 'custom-gis-pin',
        html: `
          <div style="
            background-color: ${pinColor};
            width: 14px;
            height: 14px;
            border-radius: 50%;
            border: 2px solid #0f172a;
            box-shadow: 0 0 10px ${pinColor};
            cursor: pointer;
          "></div>
        `,
        iconSize: [14, 14],
        iconAnchor: [7, 7],
      });

      const marker = L.marker([lat, lng], { icon: customIcon });

      marker.on('click', () => {
        setSelectedFeature(feature);
      });

      marker.bindTooltip(
        `<strong>${feature.properties.project_name}</strong><br/><span style="font-family:monospace;font-size:10px;">${cat} RISK (${feature.properties.district})</span>`,
        { direction: 'top', className: 'gis-tooltip' }
      );

      markersLayerRef.current?.addLayer(marker);
    });

    if (bounds.length > 0 && mapInstanceRef.current) {
      mapInstanceRef.current.fitBounds(bounds, { padding: [50, 50], maxZoom: 10 });
    }
  }, [geoData]);

  return (
    <div className="space-y-6">
      {/* Title & Filters */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <MapPin className="w-6 h-6 text-amber-500" />
            <span>GIS Geospatial Risk Command Map</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Geographic hotspot overlay with multi-district risk categorization
          </p>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={stateFilter}
            onChange={(e) => setStateFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
          >
            <option value="">All States</option>
            <option value="Maharashtra">Maharashtra</option>
            <option value="Karnataka">Karnataka</option>
            <option value="Gujarat">Gujarat</option>
            <option value="Tamil Nadu">Tamil Nadu</option>
          </select>

          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-amber-500"
          >
            <option value="">All Risk Tiers</option>
            <option value="HIGH">High Delay Risk</option>
            <option value="MEDIUM">Medium Delay Risk</option>
            <option value="LOW">Low Delay Risk</option>
          </select>
        </div>
      </div>

      {/* Map Container */}
      <div className="relative rounded-2xl overflow-hidden border border-slate-800 h-[640px] shadow-2xl">
        {/* Persistent synthetic coordinate disclaimer badge overlay */}
        <div className="absolute top-4 left-4 z-[1000] bg-slate-900/90 border border-amber-500/50 backdrop-blur-md px-3 py-2 rounded-xl text-xs font-mono shadow-2xl max-w-sm">
          <div className="flex items-center gap-2 text-amber-400 font-bold mb-0.5">
            <AlertTriangle className="w-3.5 h-3.5 text-amber-400 shrink-0" />
            <span>DEMONSTRATION DATA</span>
          </div>
          <p className="text-[11px] text-slate-300">
            Synthetic GIS coordinates for software validation. Does not represent actual cadastral survey boundaries or acquired land parcels.
          </p>
        </div>

        {/* Legend Overlay */}
        <div className="absolute bottom-4 left-4 z-[1000] bg-slate-900/90 border border-slate-800 backdrop-blur-md px-3 py-2.5 rounded-xl text-xs font-mono shadow-2xl flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-red-500 shadow-sm shadow-red-500/50" />
            <span className="text-slate-300">High Risk (≥70)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-amber-500 shadow-sm shadow-amber-500/50" />
            <span className="text-slate-300">Medium (40-69)</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-3 h-3 rounded-full bg-emerald-500 shadow-sm shadow-emerald-500/50" />
            <span className="text-slate-300">Low (&lt;40)</span>
          </div>
        </div>

        {/* Map Canvas */}
        <div ref={mapContainerRef} className="w-full h-full" />

        {/* Selected Project Drawer */}
        {selectedFeature && (
          <div className="absolute top-4 right-4 bottom-4 z-[1000] w-80 bg-slate-900/95 border border-slate-800 rounded-2xl p-5 backdrop-blur-xl shadow-2xl overflow-y-auto flex flex-col justify-between">
            <div>
              <div className="flex items-start justify-between gap-2 pb-3 border-b border-slate-800 mb-4">
                <div>
                  <span className="font-mono text-[10px] text-amber-400 font-bold">
                    {selectedFeature.properties.project_id}
                  </span>
                  <h3 className="text-sm font-bold text-white mt-0.5">
                    {selectedFeature.properties.project_name}
                  </h3>
                </div>
                <button
                  onClick={() => setSelectedFeature(null)}
                  className="p-1 rounded-lg text-slate-400 hover:text-white"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-3 text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Delay Risk Level:</span>
                  <RiskBadge category={selectedFeature.properties.risk_category} size="sm" />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Jurisdiction:</span>
                  <span className="font-medium text-slate-200">
                    {selectedFeature.properties.district}, {selectedFeature.properties.state}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Project Type:</span>
                  <span className="font-medium text-slate-200">
                    {selectedFeature.properties.project_type}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Current Stage:</span>
                  <span className="font-medium text-slate-200">
                    {selectedFeature.properties.current_stage}
                  </span>
                </div>
                <div className="flex items-center justify-between font-mono">
                  <span className="text-slate-400">Land Scale:</span>
                  <span className="text-slate-200 font-semibold">
                    {selectedFeature.properties.land_area_ha} ha ({selectedFeature.properties.affected_families} families)
                  </span>
                </div>
              </div>
            </div>

            <button
              onClick={() => navigate(`/projects/${selectedFeature.properties.id}`)}
              className="w-full mt-6 py-2.5 px-3 rounded-xl bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 text-slate-950 text-xs font-bold flex items-center justify-center gap-2 shadow-lg shadow-amber-500/20 transition-all"
            >
              <span>Inspect Full Project Intelligence</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
