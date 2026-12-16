"""Exact asset inputs and primitive-local scope of the front-cloth review."""
BASE_BLEND="fd3b7840bf996baf58e45e848483d31f516bfc903d34633c8d52a56af3a8f55e"
BASE_GLB="a3c68efc9082aecf44a45ad9de55cb4bf6c965d7093cfa93c12105954f2c0c96"
PREFIX="K_Front_"
DYE={o:{"K_Wine":"WineOuter"} for o in ("K_Hood","K_Mantle","K_MantleLap","K_Collar")}
DYE["K_Mantle"]["K_Brass"]="BoundEdging"
DYE["K_MantleLap"]["K_Brass"]="BoundEdging"
DYE.update({
    "K_Tailoring":{"K_Bodice":"Bodice","K_BodiceSide":"BodiceSide",
                   "K_BodiceCenter":"BodiceCenter","K_Leather":"TailoringThread"},
    "K_Filigree":{"K_Leather":"TailoringThread"},
    "K_Outfit":{"K_Charcoal":"Charcoal"},
    "K_TunicPanels":{"K_Charcoal":"Charcoal"},
})
SPLIT=("K_Filigree","K_Brass","CrossThread")
