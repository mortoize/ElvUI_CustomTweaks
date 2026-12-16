local E, L, V, P, G = unpack(ElvUI)
local B = E:GetModule("Bags")
local CT = E:GetModule("CustomTweaks")
local isEnabled = E.private["bags"].enable and E.private["CustomTweaks"] and E.private["CustomTweaks"]["BagButtons"] and true or false

--Cache global variables
local _G = _G
local unpack = unpack

local CreateFrame = CreateFrame
local GetNumBankSlots = GetNumBankSlots
local ToggleFrame = ToggleFrame
local IsShiftKeyDown = IsShiftKeyDown

---
-- GLOBALS: BagItemAutoSortButton, BankFrame
---

P["CustomTweaks"]["BagButtons"] = {
	["stackButton"] = false,
	["style"] = "ICON",
	["buttonColor"] = {r = 0.3, g = 0.3, b = 0.3}
}

local function ConfigTable()
	E.Options.args.CustomTweaks.args.Bags.args.options.args.BagButtons = {
		type = "group",
		name = "BagButtons",
		get = function(info) return E.db.CustomTweaks["BagButtons"][info[#info]] end,
		set = function(info, value) E.db.CustomTweaks["BagButtons"][info[#info]] = value; CT:SetBagButtonStylePosition(); CT:SetBagButtonStylePosition(true); end,
		args = {
			stackButton = {
				order = 1,
				type = "toggle",
				name = L["Add 'Stack' Button"],
				disabled = function() return not isEnabled end
			},
			style = {
				order = 2,
				type = "select",
				name = L["Button Style"],
				disabled = function() return not isEnabled end,
				values = {
					["ICON"] = L["Icons"],
					["TEXTURE"] = L["Textures"]
				}
			},
			buttonColor = {
				order = 3,
				type = "color",
				name = L["Button Color"],
				disabled = function() return not isEnabled or E.db.CustomTweaks.BagButtons.style == "ICON" end,
				hasAlpha = false,
				get = function(info)
					local t = E.db.CustomTweaks.BagButtons[info[#info]]
					local d = P.CustomTweaks.BagButtons[info[#info]]
					return t.r, t.g, t.b, t.a, d.r, d.g, d.b
				end,
				set = function(info, r, g, b)
					E.db.CustomTweaks.BagButtons[info[#info]] = {}
					local t = E.db.CustomTweaks.BagButtons[info[#info]]
					t.r, t.g, t.b = r, g, b
					CT:SetButtonColors()
					CT:SetButtonColors(true)
				end
			}
		}
	}
end
CT.Configs["BagButtons"] = ConfigTable
if not isEnabled then return; end


local labels={sortButton=L['Sort Bags'],bagsButton=L['Toggle Bags'],stackButton=L['Stack'],purchaseBagButton=L['Purchase Bags'],vendorGraysButton=L['Vendor Grays']}
function CT:SetBagButtonStylePosition(isBank)
 local frame=_G[isBank and'ElvUI_BankContainerFrame'or'ElvUI_ContainerFrame'];if not frame then return end
 local db=E.db.CustomTweaks.BagButtons
 for key,label in pairs(labels)do
  local button=frame[key]
  if button then
   if not button.mortoizeClassicLabel then
    local text=button:CreateFontString(nil,'OVERLAY');text:FontTemplate(nil,9);text:SetPoint('CENTER');text:SetText(label)
    button.mortoizeClassicLabel=text
   end
   local textMode=db.style=='TEXTURE';button.mortoizeClassicLabel:SetShown(textMode)
   local texture=button:GetNormalTexture();if texture then texture:SetAlpha(textMode and 0 or 1)end
   button:Size(textMode and 55 or 20,textMode and 10 or 20)
   if textMode then button:SetBackdropColor(db.buttonColor.r,db.buttonColor.g,db.buttonColor.b)end
  end
 end
 -- Native Stack button and all native click handlers are retained.
 if frame.stackButton then frame.stackButton:SetShown(db.stackButton)end
end
CT.SetButtonColors=CT.SetBagButtonStylePosition
hooksecurefunc(B,'ConstructContainerFrame',function(_,_,isBank)CT:SetBagButtonStylePosition(isBank)end)
hooksecurefunc(E,'UpdateBags',function()CT:SetBagButtonStylePosition();CT:SetBagButtonStylePosition(true)end)
