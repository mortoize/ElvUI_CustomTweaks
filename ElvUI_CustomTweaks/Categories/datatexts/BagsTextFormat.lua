local E, L, V, P, G = unpack(ElvUI)
local DT = E:GetModule("DataTexts")
local CT = E:GetModule("CustomTweaks")
local isEnabled = E.private["CustomTweaks"] and E.private["CustomTweaks"]["BagsTextFormat"] and true or false

--Cache global variables
local unpack = unpack
local join = string.join
local GetContainerNumFreeSlots = GetContainerNumFreeSlots
local GetContainerNumSlots = GetContainerNumSlots
local NUM_BAG_SLOTS = NUM_BAG_SLOTS

local displayString = ""
local lastPanel

P["CustomTweaks"]["BagsTextFormat"] = {
	["textFormat"] = "USED_TOTAL",
}

local function ConfigTable()
	E.Options.args.CustomTweaks.args.Datatexts.args.options.args.BagsTextFormat = {
		type = "group",
		name = "BagsTextFormat",
		get = function(info) return E.db.CustomTweaks.BagsTextFormat[info[#info]] end,
		set = function(info, value) E.db.CustomTweaks.BagsTextFormat[info[#info]] = value; CT:UpdateDatatext() end,
		args = {
			textFormat = {
				order = 1,
				type = "select",
				name = L["Bags Text Format"],
				disabled = function() return not isEnabled end,
				values = {
					["FREE"] = L["Only Free Slots"],
					["USED"] = L["Only Used Slots"],
					["FREE_TOTAL"] = L["Free/Total"],
					["USED_TOTAL"] = L["Used/Total"],
				},
			},
		},
	}
end
CT.Configs["BagsTextFormat"] = ConfigTable
if not isEnabled then return; end

function CT:UpdateDatatext()DT:LoadDataTexts()end
