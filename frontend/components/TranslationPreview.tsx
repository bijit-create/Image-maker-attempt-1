import React from 'react';

interface TranslationPreviewProps {
  originalSvg: string;
  translatedSvg: string;
  showDiff?: boolean;
}

export const TranslationPreview: React.FC<TranslationPreviewProps> = ({
  originalSvg,
  translatedSvg,
  showDiff = false
}) => {
  return (
    <div className="translation-preview">
      <div className="svg-container">
        <div dangerouslySetInnerHTML={{ __html: translatedSvg }} />
      </div>
    </div>
  );
};

export default TranslationPreview;
