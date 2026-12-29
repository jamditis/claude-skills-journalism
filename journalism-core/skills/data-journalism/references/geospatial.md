## Working with geospatial data

### Geocoding data

#### U.S. Census Geocoder

**Best for:** U.S. addresses only. Returns Census geography (tract, block, FIPS codes) along with coordinates, essential for joining with Census demographic data.

**Pros:** Free, with no API key. Returns coordinates and the state, county, tract, and block codes that join to Census data.

**Cons:** U.S. addresses only, up to 10,000 in each batch. Weaker on PO boxes, rural routes, and new buildings.

```python
# pip install censusgeocode pandas
import censusgeocode as cg
import pandas as pd

FIELDS = ["id", "street", "city", "state", "zip"]   # the only keys addressbatch accepts


def census_geocode(df, id_col="id", street_col="street", city_col="city",
                   state_col="state", zip_col="zip", chunk_size=9999):
    """Adds match, matchtype, parsed, lat, lon, statefp, countyfp, tract, block."""
    send = df.rename(columns={id_col: "id", street_col: "street", city_col: "city",
                              state_col: "state", zip_col: "zip"})[FIELDS].fillna("").astype(str)
    rows = []
    for i in range(0, len(send), chunk_size):
        rows += cg.addressbatch(send.iloc[i:i + chunk_size].to_dict("records"), returntype="geographies")
    return pd.DataFrame(rows)


# dtype keeps the leading zero in ZIP codes such as 07043
addresses = pd.read_csv("data/raw/addresses.csv", dtype={"zip": str})
addresses["id"] = addresses.index.astype(str)
results = census_geocode(addresses)
joined = addresses.merge(results, on="id", how="left", validate="1:1")
print(f"Matched {joined['match'].fillna(False).astype(bool).mean():.1%}")
```

Report the match rate, and look at who is missing. Unmatched addresses are often in rural, new, or poor areas, so dropping them can bias a map. The service receives the addresses; do not send the addresses of victims or confidential sources.

#### Google Maps Geocoder

**Best for:** International addresses, messy addresses, and rows that the Census service could not match.

**Cons:** Needs an API key and a billing account. $5 per 1,000 requests after [10,000 free requests a month](https://developers.google.com/maps/billing-and-pricing/pricing). No Census codes, so you need a spatial join. The terms limit how long you can store results and where you can map them; read them before you publish a dataset.

```python
import os

import googlemaps
import pandas as pd


def google_geocode(df: pd.DataFrame, address_col: str) -> pd.DataFrame:
    client = googlemaps.Client(key=os.environ["GOOGLE_MAPS_API_KEY"])

    def lookup(address):
        hits = client.geocode(address)
        if not hits:
            return {"lat": None, "lon": None, "precision": None}
        geometry = hits[0]["geometry"]
        return {"lat": geometry["location"]["lat"], "lon": geometry["location"]["lng"],
                "precision": geometry["location_type"]}

    return df.join(pd.DataFrame([lookup(a) for a in df[address_col]], index=df.index))
```

Check `precision`. `ROOFTOP` is an address. `APPROXIMATE` can be the center of a town, which puts many false points in one place.

### GeoPandas

Three mistakes cause most wrong maps:

- **Wrong CRS for measurement.** Never measure in degrees (EPSG:4326) or Web Mercator (EPSG:3857). At New Jersey's latitude, Web Mercator makes areas about 1.7 times too large, and a "1 km" buffer reaches only about 760 meters. Use an equal-area CRS for area and a local UTM zone for distance.
- **Setting instead of converting.** `set_crs` labels data that has no CRS. `to_crs` converts it.
- **Points on a border.** A spatial join can match one point to two areas or to none. Count the rows before and after.

```python
import geopandas as gpd
import pandas as pd

areas = gpd.read_file("data/raw/boundaries.geojson")  # also reads .shp, .gpkg, and URLs
df = pd.read_csv("data/raw/locations.csv")
points = gpd.GeoDataFrame(
    df, geometry=gpd.points_from_xy(df["longitude"], df["latitude"]), crs="EPSG:4326")

# Area: EPSG:5070 is equal-area for the contiguous US. Choose another one elsewhere.
areas["area_km2"] = areas.to_crs("EPSG:5070").area / 1e6

# Distance: a local UTM zone, for data that fits in one zone
utm = points.estimate_utm_crs()
buffers = points.set_geometry(points.to_crs(utm).buffer(1000)).to_crs("EPSG:4326")

# Points in polygons
joined = gpd.sjoin(points, areas.to_crs(points.crs), how="left", predicate="within")
print(len(points), "points,", len(joined), "joined rows,",
      joined["index_right"].isna().sum(), "with no area")

# Merge areas that share a value, for example counties into states
states = areas[["state", "population", "geometry"]].dissolve(by="state", aggfunc="sum")

# Keep one geometry column in each file
buffers.to_file("data/processed/buffers.geojson", driver="GeoJSON")
areas.to_parquet("data/processed/areas.parquet")
```

### Geo-Visualization with `.explore()`, `lonboard` and Datawrapper

#### `.explore()`

**Best for:** Quick exploration and prototyping during data analysis.

**Pros:** Built into GeoPandas, method is available on any GeoDataFrame. Great for exploratory data analysis, checking that your data looks right, exploring spatial patterns, and iterating quickly on map designs.

**Cons:** Becomes slow with large datasets (>100k features). Limited customization compared to dedicated mapping libraries. Requires extra dependencies to be installed.

**Use when:** You're in the middle of analysis and want to quickly visualize your GeoDataFrame without switching tools.

**Required dependencies:**
```bash
pip install folium mapclassify matplotlib
```
- `folium` - Required for `.explore()` to work at all (renders the interactive map)
- `mapclassify` - Required when using `scheme=` parameter for classification (e.g., 'naturalbreaks', 'quantiles', 'equalinterval')
- `matplotlib` - Required for colormap (`cmap=`) support

```python
import geopandas as gpd
# folium, mapclassify, and matplotlib must be installed but don't need to be imported
# geopandas imports them automatically when you call .explore()

# Basic interactive map (uses folium under the hood)
gdf.explore()

# Choropleth map with customization
# (requires mapclassify for scheme parameter)
gdf.explore(
    column='population',           # Column for color scale
    cmap='YlOrRd',                 # Matplotlib colormap
    scheme='naturalbreaks',        # Classification scheme (needs mapclassify)
    k=5,                           # Number of bins
    legend=True,
    tooltip=['name', 'population'],  # Columns to show on hover
    popup=True,                    # Show all columns on click
    tiles='CartoDB positron',      # Background tiles
    style_kwds={'color': 'black', 'weight': 0.5}  # Border style
)
```

#### `lonboard`

**Best for:** Large datasets and high-performance visualization in Jupyter notebooks.

**Pros:** GPU-accelerated rendering via deck.gl can handle millions of points smoothly. Excellent interactivity, pan, zoom, and hover work fluidly even with massive datasets. Native support for GeoArrow format for efficient data transfer.

**Cons:** Requires separate installation (`pip install lonboard`). Styling options are more technical (RGBA arrays, deck.gl conventions).

**Use when:** You have large point datasets (crime incidents, sensor readings, business locations) or need smooth interactivity with 100k+ features.

```python
import geopandas as gpd
from lonboard import viz, Map, ScatterplotLayer, PolygonLayer

# Quick visualization (auto-detects geometry type)
viz(gdf)

# Custom ScatterplotLayer for points
layer = ScatterplotLayer.from_geopandas(
    gdf,
    get_radius=100,
    get_fill_color=[255, 0, 0, 200],  # RGBA
    pickable=True
)
m = Map(layer)
m

# PolygonLayer with color based on column
from lonboard.colormap import apply_continuous_cmap
import matplotlib.pyplot as plt

values = gdf['value']
scaled = (values - values.min()) / (values.max() - values.min())  # must be 0 to 1
colors = apply_continuous_cmap(scaled.to_numpy(), plt.cm.viridis)
layer = PolygonLayer.from_geopandas(
    gdf,
    get_fill_color=colors,
    get_line_color=[0, 0, 0, 100],
    pickable=True
)
Map(layer)
```

#### Datawrapper

**Best for:** Choropleth and symbol maps for publication. The embed is responsive, accessible, and works in most CMSs.

Your data joins to one of Datawrapper's boundary files by a code (FIPS, ISO, or a name). You can also upload your own boundaries as TopoJSON. Build the first map in the web editor, then use the API to refresh its data:

```python
# Tested with datawrapper 2.1. Set the DATAWRAPPER_ACCESS_TOKEN environment variable.
import datawrapper as dw
import pandas as pd

client = dw.Datawrapper()
new_data = pd.read_csv("data/processed/unemployment_by_state.csv", dtype={"fips": str})
client.add_data("YOUR_CHART_ID", new_data)
client.publish_chart("YOUR_CHART_ID")
```

To start a map from code, use `client.create_chart(chart_type="d3-maps-choropleth", ...)`. Get the boundary ID from `client.get_basemaps()`; do not guess it. The [map guide](https://www.datawrapper.de/developer/creating-a-map) lists the other settings.

Map a rate, not a count. A map of counts is usually a map of where people live.
