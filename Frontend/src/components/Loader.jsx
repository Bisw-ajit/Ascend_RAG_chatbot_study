import React, { useEffect } from 'react';

const Loader = ({ onComplete }) => {
  useEffect(() => {
    const timer = setTimeout(() => {
      onComplete();
    }, 3000);
    return () => clearTimeout(timer);
  }, [onComplete]);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-[#0a0a0a]">
      <style>{`
        @keyframes dominos {
          50% { opacity: 0.7; }
          75% { transform: rotate(90deg); }
          80% { opacity: 1; }
        }
        .domino {
          position: absolute;
          top: 50%;
          height: 7px;
          width: 35px;
          background: #fff;
          animation: dominos 1s ease infinite;
          box-shadow: 2px 2px 3px 0px black;
        }
      `}</style>
      <div className="relative w-[60px] h-[60px] flex justify-center items-center">
        <span className="domino" style={{ left: '80px', animationDelay: '0.125s' }} />
        <span className="domino" style={{ left: '70px', animationDelay: '0.3s' }} />
        <span className="domino" style={{ left: '60px', animationDelay: '0.425s' }} />
        <span className="domino" style={{ left: '50px', animationDelay: '0.54s' }} />
        <span className="domino" style={{ left: '40px', animationDelay: '0.665s' }} />
        <span className="domino" style={{ left: '30px', animationDelay: '0.79s' }} />
        <span className="domino" style={{ left: '20px', animationDelay: '0.915s' }} />
        <span className="domino" style={{ left: '10px', animationDelay: '0s' }} />
      </div>
    </div>
  );
};

export default Loader;
