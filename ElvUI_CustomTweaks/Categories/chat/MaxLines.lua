local E, L, V, P, G = unpack(ElvUI)
local CH = E:GetModule("Chat")
local CT = E:GetModule("CustomTweaks")
local isEnabled = E.private["chat"].enable and E.private["CustomTweaks"] and E.private["CustomTweaks"]["ChatMaxLines"] and true or false

--Cache global variables
local _G = _G
local pairs = pairs

---
-- GLOBALS: CHAT_FRAMES
---

P["CustomTweaks"]["ChatMaxLines"] = {
	["MaxLines"] = 128,
}

local UpdateMaxLines
local function ConfigTable()
	E.Options.args.CustomTweaks.args.Chat.args.options.args.ChatMaxLines = {
		type = "group",
		name = "ChatMaxLines",
		get = function(info) return E.db.CustomTweaks.ChatMaxLines[info[#info]] end,
		set = function(info, value) E.db.CustomTweaks.ChatMaxLines[info[#info]] = value; UpdateMaxLines() end,
		args = {
			MaxLines = {
				get = function()return E.db.chat.maxLines end,
				set = function(_,value)
     E.db.CustomTweaks.ChatMaxLines.MaxLines=value
     E.db.CustomTweaks.ChatMaxLines.native7=true;E.db.chat.maxLines=value;UpdateMaxLines()
    end,
				order = 1,
				type = "range",
				name = L["Max Lines"],
				desc = L["The max amount of messages kept in chat before they get replaced by new messages. Changing this setting will clear the chat in all windows."],
				disabled = function() return not isEnabled end,
				min = 1, max = 5000, step = 1,
			},
		},
	}
end
CT.Configs["ChatMaxLines"] = ConfigTable
if not isEnabled then return; end

function UpdateMaxLines()
 local legacy=E.db.CustomTweaks.ChatMaxLines
 if not legacy.native7 then E.db.chat.maxLines=legacy.MaxLines;legacy.native7=true end
 local wanted=E.db.chat.maxLines;local changed=false
 for _,name in pairs(CHAT_FRAMES)do local frame=_G[name];if frame and frame:GetMaxLines()~=wanted then frame:SetMaxLines(wanted);changed=true end end
 if changed and E.db.chat.chatHistory then
  local sound=CH.SoundPlayed;CH.SoundPlayed=true;CH:DisplayChatHistory();CH.SoundPlayed=sound
 end
end
hooksecurefunc(CH,'Initialize',UpdateMaxLines)
hooksecurefunc(E,'UpdateChat',UpdateMaxLines)
