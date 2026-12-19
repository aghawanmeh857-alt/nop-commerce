"""Build a nopCommerce 5.00 catalog import from the KHOTWA snapshot."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

directory = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
for argument in ("size-id", "gender-id", "men-id", "women-id"):
    parser.add_argument("--" + argument, required=True, type=int)
args = parser.parse_args()
if min(vars(args).values()) < 1 or args.men_id == args.women_id:
    parser.error("Use positive database IDs and different IDs for Men and Women.")

catalog = json.loads((directory / "store-catalog.json").read_text(encoding="utf-8"))
namespace = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
relationships = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
package = "http://schemas.openxmlformats.org/package/2006/relationships"
ET.register_namespace("r", relationships)
ET.register_namespace("", namespace)
q = lambda name: f"{{{namespace}}}{name}"
sheet = ET.Element(q("worksheet"))
ET.SubElement(sheet, q("sheetFormatPr"), defaultRowHeight="15", outlineLevelRow="1")
data = ET.SubElement(sheet, q("sheetData"))

def column(number):
    letters = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters

def write_row(values, group=False):
    row_number = len(data) + 1
    attributes = {"r": str(row_number)}
    if group:
        attributes["outlineLevel"] = "1"
    row = ET.SubElement(data, q("row"), attributes)
    for index, value in enumerate(values, 1):
        if value is None:
            continue
        address = column(index) + str(row_number)
        if isinstance(value, (bool, int, float)):
            field_type = "b" if isinstance(value, bool) else "n"
            cell = ET.SubElement(row, q("c"), r=address, t=field_type)
            ET.SubElement(cell, q("v")).text = str(int(value) if field_type == "b" else value)
        else:
            cell = ET.SubElement(row, q("c"), r=address, t="inlineStr")
            inline = ET.SubElement(cell, q("is"))
            ET.SubElement(inline, q("t")).text = value

attributes = ["AttributeId", "AttributeName", "DefaultValue", "ValidationMinLength", "ValidationMaxLength",
              "ValidationFileAllowedExtensions", "ValidationFileMaximumSize", "AttributeTextPrompt",
              "AttributeIsRequired", "AttributeControlType", "AttributeDisplayOrder", "ProductAttributeValueId",
              "ValueName", "AttributeValueType", "AssociatedProductId", "ColorSquaresRgb", "ImageSquaresPictureId",
              "PriceAdjustment", "PriceAdjustmentUsePercentage", "WeightAdjustment", "Cost", "CustomerEntersQty",
              "Quantity", "IsPreSelected", "DisplayOrder", "PictureIds"]
specifications = ["AttributeType", "SpecificationAttribute", "CustomValue", "SpecificationAttributeOptionId",
                  "AllowFiltering", "ShowOnProductPage", "DisplayOrder"]
write_row(["Name", "SKU", "Published", "ShortDescription", "FullDescription", "ProductType",
           "VisibleIndividually", "Price", "Categories", "Picture1", "IsShipEnabled", "ShowOnHomepage", "DisplayOrder"])
for product in catalog["Products"]:
    image = directory / product["Image"]
    if not image.is_file():
        raise FileNotFoundError(image)
    write_row([product["Name"], product["SKU"], True, product.get("ShortDescription"), product.get("FullDescription"),
               5, True, product["Price"], ";".join(c["Name"] for c in product["Categories"]), str(image),
               True, product["ShowOnHomepage"], product["DisplayOrder"]])
    write_row([None, None, *attributes], group=True)
    for order, size in enumerate(product["Sizes"]):
        write_row([None, None, args.size_id, "Size", None, None, None, None, None, "EU size", True, 1, 0,
                   0, size["Name"], 0, 0, None, 0, 0, False, 0, 0, False, 1, False, order, None], group=True)
    option_id = {"Men": args.men_id, "Women": args.women_id}[product["Gender"]]
    write_row([None, None, *specifications], group=True)
    write_row([None, None, 0, args.gender_id, None, option_id, True, False, 0], group=True)

workbook = ET.Element(q("workbook"))
sheets = ET.SubElement(workbook, q("sheets"))
ET.SubElement(sheets, q("sheet"), {"name": "Product", "sheetId": "1", "{" + relationships + "}id": "rId1"})
types = """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
def relation(kind, target):
    return f'<Relationships xmlns="{package}"><Relationship Id="rId1" Type="{relationships}/{kind}" Target="{target}"/></Relationships>'

output = directory / "catalog-import.xlsx"
with ZipFile(output, "w", ZIP_DEFLATED) as archive:
    archive.writestr("[Content_Types].xml", types)
    archive.writestr("_rels/.rels", relation("officeDocument", "xl/workbook.xml"))
    archive.writestr("xl/workbook.xml", ET.tostring(workbook, encoding="utf-8", xml_declaration=True))
    archive.writestr("xl/_rels/workbook.xml.rels", relation("worksheet", "worksheets/sheet1.xml"))
    archive.writestr("xl/worksheets/sheet1.xml", ET.tostring(sheet, encoding="utf-8", xml_declaration=True))
print(f"{len(catalog['Products'])} products written to {output}")
