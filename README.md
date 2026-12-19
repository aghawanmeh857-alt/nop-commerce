# KHOTWA

KHOTWA is a bilingual footwear store built with nopCommerce 5.00.2. The catalog has 60 shoes across casual, formal, sports and hiking categories, with EU size options and Men/Women filters. The store uses Summit for its design.

## Run locally

1. Install the .NET SDK pinned in [global.json](global.json) and start a local SQL Server.
2. Open [src/NopCommerce.sln](src/NopCommerce.sln) in Visual Studio. Run Nop.Web, or run the command below from the repository root.
3. Complete the installation wizard using a fresh database and a new administrator account. Leave sample data off.
4. Download and install Summit and Summit Settings from the [official nopCommerce Marketplace listing](https://www.nopcommerce.com/en/summit-outdoor-theme-foxnetsoftcom). Select Summit in General Settings.
5. Recreate the four categories from [the catalog snapshot](project-data/store-catalog.json) using the exact base category names. Add Arabic as a store language and use the Arabic names and descriptions in the snapshot. Use the saved category photos, KHOTWA logo and Summit banner images referenced in the JSON.
6. Create a Size product attribute if it is missing, and create the Gender specification attribute with Men and Women options. Enable product attribute and specification attribute import in Catalog Settings. Use the IDs displayed in their edit pages to build and upload the catalog import.

```powershell
dotnet run --project src/Presentation/Nop.Web/Nop.Web.csproj
python project-data/build-import.py --size-id SIZE_ID --gender-id GENDER_ID --men-id MEN_OPTION_ID --women-id WOMEN_OPTION_ID
```

The import workbook uses absolute local image paths, so build it on the same machine as the nopCommerce server. Import it under **Catalog → Products → Import**. It adds the English product text, price, required EU size options, gender filters and featured products. The Arabic product text, store topics, banner copy and voucher are in the snapshot for configuration in the admin panel.

Set up PayPal Commerce with your own Sandbox account if you want to test payment. Install Asyntai separately and link your own chatbot. Developer credentials, customer and order records, and the live database are excluded from this repository.

See the [nopCommerce README](README.nopCommerce.md) and [upstream license](LICENSE.md) for platform details.
