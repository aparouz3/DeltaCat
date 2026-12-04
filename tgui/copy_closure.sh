#!/bin/bash
# Copies the closure of files needed to compile DialogCell + ChatMessageCell
# from the Telegram donor repo into the tgui module.
set -e

DONOR="C:/Users/pro 7/Desktop/VibeCodes/Telegram-donor/TMessagesProj/src/main/java/org/telegram"
DST="C:/Users/pro 7/Desktop/VibeCodes/DeltaCat/tgui/src/main/java/org/telegram"

# Core UI files (already copied manually)
CORE="ui/Cells/DialogCell.java
ui/Cells/ChatMessageCell.java
ui/Cells/BaseCell.java
ui/Cells/IMessageCell.java
ui/ActionBar/Theme.java
ui/ActionBar/ThemeColors.java
ui/ActionBar/ThemeDescription.java
messenger/Emoji.java
messenger/EmojiData.java"

# Components needed by ChatMessageCell (from its imports list)
COMPONENTS="ui/Components/AnimatedEmojiDrawable.java
ui/Components/AnimatedEmojiSpan.java
ui/Components/AnimatedFileDrawable.java
ui/Components/AnimatedFloat.java
ui/Components/AnimatedNumberLayout.java
ui/Components/AnimatedTextView.java
ui/Components/AnimationProperties.java
ui/Components/AudioVisualizerDrawable.java
ui/Components/AvatarDrawable.java
ui/Components/AvatarsDrawable.java
ui/Components/AvatarsListDrawable.java
ui/Components/BackgroundGradientDrawable.java
ui/Components/ButtonBounce.java
ui/Components/CheckBoxBase.java
ui/Components/ClipRoundedDrawable.java
ui/Components/ColoredImageSpan.java
ui/Components/CubicBezierInterpolator.java
ui/Components/EmptyStubSpan.java
ui/Components/FloatSeekBarAccessibilityDelegate.java
ui/Components/ForegroundColorSpanThemable.java
ui/Components/FormattedDateSpan.java
ui/Components/ForwardBackground.java
ui/Components/InfiniteProgress.java
ui/Components/LinkPath.java
ui/Components/LinkSpanDrawable.java
ui/Components/LoadingDrawable.java
ui/Components/MediaActionDrawable.java
ui/Components/MessageBackgroundDrawable.java
ui/Components/MotionBackgroundDrawable.java
ui/Components/MsgClockDrawable.java
ui/Components/PostRunnableHolder.java
ui/Components/QuoteHighlight.java
ui/Components/QuoteSpan.java
ui/Components/RLottieDiceDrawable.java
ui/Components/RLottieDrawable.java
ui/Components/RadialProgress2.java
ui/Components/Reactions/ReactionsLayoutInBubble.java
ui/Components/RecyclerListView.java
ui/Components/ReplyMessageLine.java
ui/Components/RoundVideoPlayingDrawable.java
ui/Components/SeekBar.java
ui/Components/SeekBarAccessibilityDelegate.java
ui/Components/SeekBarWaveform.java
ui/Components/SizeNotifierFrameLayout.java
ui/Components/SlotsDrawable.java
ui/Components/StaticLayoutEx.java
ui/Components/StickerSetLinkIcon.java
ui/Components/SuggestionOffer.java
ui/Components/SummaryIcon.java
ui/Components/Text.java
ui/Components/TextStyleSpan.java
ui/Components/TimerParticles.java
ui/Components/TopicButton.java
ui/Components/TopicSeparator.java
ui/Components/TornEdge.java
ui/Components/TranscribeButton.java
ui/Components/TypefaceSpan.java
ui/Components/URLSpanBotCommand.java
ui/Components/URLSpanBrowser.java
ui/Components/URLSpanMono.java
ui/Components/URLSpanNoUnderline.java
ui/Components/VectorAvatarThumbDrawable.java
ui/Components/VideoForwardDrawable.java
ui/Components/chat/ChatActivityDraftMessageMeasureController.java
ui/Components/poll/PollAttachedMediaPack.java
ui/Components/poll/PollContentDrawable.java
ui/Components/poll/PollUtils.java
ui/Components/poll/buttons/PollAddButtonDrawable.java
ui/Components/poll/buttons/PollButtonDrawable.java
ui/Components/poll/buttons/PollInstantButtonDrawable.java
ui/Components/spoilers/SpoilerEffect.java
ui/Components/spoilers/SpoilerEffect2.java"

# DialogCell-specific components
DIALOG_COMPONENTS="ui/Components/AnimatedEmojiDrawable.java
ui/Components/AnimatedEmojiSpan.java
ui/Components/AnimatedFloat.java
ui/Components/AvatarDrawable.java
ui/Components/BubbleCounterPath.java
ui/Components/ButtonBounce.java
ui/Components/CanvasButton.java
ui/Components/CheckBox2.java
ui/Components/ColoredImageSpan.java
ui/Components/CubicBezierInterpolator.java
ui/Components/DialogCellTags.java
ui/Components/EmptyStubSpan.java
ui/Components/ForegroundColorSpanThemable.java
ui/Components/Forum/ForumBubbleDrawable.java
ui/Components/Forum/ForumUtilities.java
ui/Components/PhotoBubbleClip.java
ui/Components/Premium/PremiumGradient.java
ui/Components/PullForegroundDrawable.java
ui/Components/RLottieDrawable.java
ui/Components/StaticLayoutEx.java
ui/Components/StatusDrawable.java
ui/Components/SwipeGestureSettingsView.java
ui/Components/Text.java
ui/Components/TextStyleSpan.java
ui/Components/TimerDrawable.java
ui/Components/TypefaceSpan.java
ui/Components/URLSpanNoUnderline.java
ui/Components/URLSpanNoUnderlineBold.java
ui/Components/VectorAvatarThumbDrawable.java
ui/Components/dialogs/DialogMediaIconsHelper.java
ui/Components/spoilers/SpoilerEffect.java"

# Copy all files
for f in $CORE $COMPONENTS $DIALOG_COMPONENTS; do
  if [ -f "$DONOR/$f" ]; then
    mkdir -p "$(dirname "$DST/$f")"
    cp "$DONOR/$f" "$DST/$f"
  else
    echo "MISSING: $f"
  fi
done

echo "Done copying closure."