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

New installs require customers to sign in before checkout. On an existing database, clear **Anonymous checkout allowed** under **Configuration → Settings → Order settings → Checkout**, then save.

### Local port already in use

The `Nop.Web` profile listens on HTTPS port `59579` and HTTP port `59580`. If Visual Studio reports `address already in use`, check which process is listening:

```powershell
Get-NetTCPConnection -LocalPort 59579,59580 -State Listen -ErrorAction SilentlyContinue |
    Select-Object LocalPort, OwningProcess
```

If the listener is an earlier instance of this project's `Nop.Web`, stop that run from its terminal or Visual Studio session. Restart the `Nop.Web` profile and check [the local storefront](https://localhost:59579/).

## Restore the KHOTWA homepage

The [homepage snapshot](project-data/homepage.json) includes the English and Arabic **About Us** content and the Summit settings for the benefits strip, activity tiles, hiking collection and shopping cards. The home page uses Summit's built-in section order.

1. In **Content management → Topics (pages)**, edit `HomepageText`. If it is missing, add a topic with that system name. Enter the standard, Arabic and English titles and bodies from `HomepageText` in the snapshot, then publish the topic. Use the editor's Code View to enter the HTML bodies.
2. Run the following from the repository root to copy the existing store photos into a public folder with stable names.

   ```powershell
   $homepageSnapshot = Get-Content -Raw -Encoding UTF8 project-data/homepage.json | ConvertFrom-Json
   $destination = 'src/Presentation/Nop.Web/wwwroot/khotwa-home'
   New-Item -ItemType Directory -Path $destination -Force | Out-Null
   foreach ($image in $homepageSnapshot.ImageFiles.PSObject.Properties) {
       Copy-Item -LiteralPath (Join-Path 'project-data/images' $image.Name) `
           -Destination (Join-Path $destination $image.Value)
   }
   ```

3. In **FoxNetSoft → Summit theme → Settings**, apply the saved `SummitSettings` values. Keep the existing hero and category settings, and leave the new activity, seasonal and shopping picture fields blank so the stylesheet can display the saved store photos. The card links use `/casual-shoes`, `/formal-shoes`, `/sports-shoes` and `/hiking-shoes`.
4. Paste [homepage.css](project-data/homepage.css) into **Custom CSS** and save. The old daily-shoe photo is excluded from the homepage setup.

Set up PayPal Commerce with your own Sandbox account if you want to test payment. Install Asyntai separately and link your own chatbot. Developer credentials, customer and order records, and the live database are excluded from this repository.

## Restore the chatbot catalog

1. In Asyntai, select the KHOTWA site and open **Knowledge Base → Add Knowledge → Spreadsheet**. Upload the [catalog CSV](project-data/chatbot-catalog.csv) to add the 60 products, their base prices in USD and EU size options.
2. Under **Plain Text**, create an entry titled `دليل أقسام خطوة | KHOTWA Shoe Guide` and paste the [bilingual guide](project-data/chatbot-shoe-guide.md). It gives the assistant a short reference for comparisons across categories.

The CSV is a catalog snapshot. Refresh the source in Asyntai after changing catalog prices or size options.

See the [nopCommerce README](README.nopCommerce.md) and [upstream license](LICENSE.md) for platform details.
